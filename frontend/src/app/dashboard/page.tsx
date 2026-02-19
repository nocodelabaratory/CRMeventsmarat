'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1'

interface DashboardData {
  total_revenue: number
  total_leads: number
  won_deals: number
  lost_deals: number
  conversion_rate: number
  projects_by_status: Record<string, number>
  leads_by_status: Record<string, number>
  overdue_tasks: number
}

export default function DashboardPage() {
  const router = useRouter()
  const [loading, setLoading] = useState(true)
  const [data, setData] = useState<DashboardData | null>(null)
  const [user, setUser] = useState<{ name: string; role: string } | null>(null)

  useEffect(() => {
    const token = localStorage.getItem('token')
    const userData = localStorage.getItem('user')
    
    if (!token) {
      router.push('/login')
      return
    }

    if (userData) {
      setUser(JSON.parse(userData))
    }

    fetchDashboard(token)
  }, [router])

  const fetchDashboard = async (token: string) => {
    try {
      const response = await fetch(`${API_URL}/dashboard/overview`, {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      })

      const result = await response.json()

      if (result.success) {
        setData(result.data)
      }
    } catch (error) {
      console.error('Error fetching dashboard:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleLogout = () => {
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    router.push('/login')
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <h1 className="text-2xl font-bold text-gray-900">Загрузка...</h1>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Sidebar */}
      <aside className="fixed inset-y-0 left-0 w-64 bg-white border-r">
        <div className="flex items-center justify-center h-16 border-b">
          <h1 className="text-xl font-bold text-gray-900">EventDecor CRM</h1>
        </div>
        <nav className="p-4 space-y-2">
          <Link href="/dashboard" className="block px-4 py-2 text-gray-700 rounded-md bg-gray-100">
            📊 Dashboard
          </Link>
          <Link href="/dashboard/leads" className="block px-4 py-2 text-gray-700 rounded-md hover:bg-gray-50">
            🎯 Лиды
          </Link>
          <Link href="/dashboard/projects" className="block px-4 py-2 text-gray-700 rounded-md hover:bg-gray-50">
            📁 Проекты
          </Link>
          <Link href="/dashboard/inventory" className="block px-4 py-2 text-gray-700 rounded-md hover:bg-gray-50">
            📦 Склад
          </Link>
          <Link href="/dashboard/documents" className="block px-4 py-2 text-gray-700 rounded-md hover:bg-gray-50">
            📄 Документы
          </Link>
          {user?.role === 'admin' && (
            <Link href="/dashboard/users" className="block px-4 py-2 text-gray-700 rounded-md hover:bg-gray-50">
              👥 Пользователи
            </Link>
          )}
        </nav>
        <div className="absolute bottom-0 w-full p-4 border-t">
          <button
            onClick={handleLogout}
            className="w-full px-4 py-2 text-red-600 rounded-md hover:bg-red-50"
          >
            Выйти
          </button>
        </div>
      </aside>

      {/* Main content */}
      <main className="ml-64 p-8">
        <div className="flex items-center justify-between mb-8">
          <h2 className="text-2xl font-bold text-gray-900">Обзор</h2>
          <div className="flex items-center space-x-4">
            <span className="text-gray-600">{user?.name}</span>
            <span className="px-2 py-1 text-xs font-medium text-white bg-blue-600 rounded">
              {user?.role === 'admin' ? 'Администратор' : user?.role === 'manager' ? 'Менеджер' : 'Исполнитель'}
            </span>
          </div>
        </div>

        {/* Stats cards */}
        <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-4 mb-8">
          <StatCard
            title="Выручка"
            value={`₽${data?.total_revenue.toLocaleString() || '0'}`}
            icon="💰"
            color="blue"
          />
          <StatCard
            title="Лиды"
            value={data?.total_leads || 0}
            icon="🎯"
            color="green"
          />
          <StatCard
            title="Сделки"
            value={data?.won_deals || 0}
            icon="✅"
            color="purple"
          />
          <StatCard
            title="Конверсия"
            value={`${data?.conversion_rate || 0}%`}
            icon="📈"
            color="orange"
          />
        </div>

        {/* Alerts */}
        {data && data.overdue_tasks > 0 && (
          <div className="p-4 mb-8 text-red-800 bg-red-50 border border-red-200 rounded-lg">
            <strong>⚠️ Просрочено задач:</strong> {data.overdue_tasks}
          </div>
        )}

        {/* Projects by status */}
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <div className="p-6 bg-white rounded-lg shadow">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Проекты по статусам</h3>
            <div className="space-y-2">
              {Object.entries(data?.projects_by_status || {}).map(([status, count]) => (
                <div key={status} className="flex items-center justify-between">
                  <span className="text-gray-600 capitalize">{translateStatus(status)}</span>
                  <span className="px-2 py-1 text-sm font-medium bg-gray-100 rounded">{count}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="p-6 bg-white rounded-lg shadow">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Лиды по статусам</h3>
            <div className="space-y-2">
              {Object.entries(data?.leads_by_status || {}).map(([status, count]) => (
                <div key={status} className="flex items-center justify-between">
                  <span className="text-gray-600 capitalize">{translateStatus(status)}</span>
                  <span className="px-2 py-1 text-sm font-medium bg-gray-100 rounded">{count}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </main>
    </div>
  )
}

function StatCard({ title, value, icon, color }: { title: string; value: string | number; icon: string; color: string }) {
  const colorClasses: Record<string, string> = {
    blue: 'bg-blue-50 text-blue-600',
    green: 'bg-green-50 text-green-600',
    purple: 'bg-purple-50 text-purple-600',
    orange: 'bg-orange-50 text-orange-600',
    red: 'bg-red-50 text-red-600',
  }

  return (
    <div className="p-6 bg-white rounded-lg shadow">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm text-gray-600">{title}</p>
          <p className="text-2xl font-bold text-gray-900 mt-1">{value}</p>
        </div>
        <div className={`p-3 rounded-lg ${colorClasses[color]}`}>
          <span className="text-2xl">{icon}</span>
        </div>
      </div>
    </div>
  )
}

function translateStatus(status: string): string {
  const translations: Record<string, string> = {
    new: 'Новый',
    contact: 'Общение',
    call: 'Звонок',
    deal_won: 'Выигран',
    deal_lost: 'Проигран',
    planning: 'Планирование',
    active: 'Активен',
    completed: 'Завершён',
    archived: 'Архив',
    todo: 'К выполнению',
    in_progress: 'В работе',
    done: 'Готово',
    report_submitted: 'Отчёт сдан',
  }
  return translations[status] || status
}
