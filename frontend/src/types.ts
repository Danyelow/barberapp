export type Role = 'cliente' | 'barbero'

export type Gender = 'mujer' | 'hombre' | 'no_binario' | 'prefiero_no_decir'

export type User = {
  id: string
  name: string
  email: string
  phone: string
  role: Role
  gender?: Gender
  barberId?: string
  barbershopId?: string
  barbershopName?: string
  speciality?: string
  rating?: number
  years?: number
}

export type BookingStatus = 'pendiente' | 'confirmada' | 'completada' | 'cancelada'

export type Booking = {
  id: string
  userId: string
  customerName: string
  customerPhone: string
  barbershopId: string
  barberId: string
  serviceId: string
  date: string
  time: string
  durationMin: number
  price: number
  status: BookingStatus
  notes?: string
  createdAt: string
  barbershopName?: string
  barbershopCover?: string
  barberName?: string
  serviceName?: string
  serviceDurationMin?: number
}

export type BookingDraft = Omit<Booking, 'id' | 'status' | 'createdAt'>
