import { createContext, useContext, useEffect, useState } from 'react'
import type { ReactNode } from 'react'
import { api } from '../api/api'
import type { RegisterInput } from '../api/api'
import type { User } from '../types'

type AuthContextValue = {
  user: User | null
  ready: boolean
  login: (email: string, password: string) => Promise<User>
  register: (input: RegisterInput) => Promise<User>
  logout: () => void
}

const AuthContext = createContext<AuthContextValue | null>(null)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [ready, setReady] = useState(false)

  useEffect(() => {
    let alive = true
    api.restoreSession().then((nextUser) => {
      if (!alive) return
      setUser(nextUser)
      setReady(true)
    })
    return () => {
      alive = false
    }
  }, [])

  useEffect(() => {
    const handleUnauthorized = () => setUser(null)
    window.addEventListener('barberapp:unauthorized', handleUnauthorized)
    return () => window.removeEventListener('barberapp:unauthorized', handleUnauthorized)
  }, [])

  const login = async (email: string, password: string) => {
    const nextUser = await api.login(email, password)
    setUser(nextUser)
    return nextUser
  }

  const register = async (input: RegisterInput) => {
    const nextUser = await api.register(input)
    setUser(nextUser)
    return nextUser
  }

  const logout = () => {
    void api.logout()
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ user, ready, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (!context) throw new Error('useAuth debe usarse dentro de AuthProvider')
  return context
}
