import { Route, Routes } from 'react-router-dom'
import { AppShell, ScrollToTop } from './components/AppShell'
import { RequireAuth } from './auth/RequireAuth'
import { PublicOnly } from './auth/PublicOnly'
import { DiscoverPage } from './pages/DiscoverPage'
import { MapPage } from './pages/MapPage'
import { BarbershopPage } from './pages/BarbershopPage'
import { BookingPage } from './pages/BookingPage'
import { BookingsPage } from './pages/BookingsPage'
import { AgendaPage } from './pages/AgendaPage'
import { ProfilePage } from './pages/ProfilePage'
import { LoginPage } from './pages/LoginPage'
import { RegisterPage } from './pages/RegisterPage'
import { NotFoundPage } from './pages/NotFoundPage'

function App() {
  return (
    <>
      <ScrollToTop />
      <Routes>
        <Route
          element={
            <RequireAuth>
              <AppShell />
            </RequireAuth>
          }
        >
          <Route index element={<DiscoverPage />} />
          <Route path="mapa" element={<MapPage />} />
          <Route path="citas" element={<BookingsPage />} />
          <Route path="agenda" element={<AgendaPage />} />
          <Route path="perfil" element={<ProfilePage />} />
          <Route path="barberia/:id" element={<BarbershopPage />} />
          <Route path="*" element={<NotFoundPage />} />
        </Route>

        <Route
          path="barberia/:id/reservar"
          element={
            <RequireAuth>
              <BookingPage />
            </RequireAuth>
          }
        />

        <Route
          path="entrar"
          element={
            <PublicOnly>
              <LoginPage />
            </PublicOnly>
          }
        />
        <Route
          path="registro"
          element={
            <PublicOnly>
              <RegisterPage />
            </PublicOnly>
          }
        />
      </Routes>
    </>
  )
}

export default App
