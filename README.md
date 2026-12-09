# BarberApp

BarberApp es una web que hice para buscar peluquerías y barberías, verlas en un mapa y reservar cita.

La idea salió de algo bastante normal: llamar a una barbería, que no contesten porque están atendiendo, y acabar teniendo que ir en persona. Con esta app se puede mirar el catálogo, elegir servicio y profesional, y pedir hora desde el móvil o desde el ordenador.

## Qué hace

- Buscar peluquerías por nombre, zona o servicio.
- Filtrar por tipo: hombres, mujeres o unisex.
- Ver peluquerías en un mapa y ordenarlas por cercanía.
- Mostrar ofertas destacadas.
- Reservar cita eligiendo servicio, profesional, día y hora.
- Ver las citas como cliente.
- Ver la agenda como barbero.
- Gestionar datos desde el panel de Django Admin.
- Funciona como PWA (se puede instalar desde el navegador).

## Tecnologías

- **Frontend:** React, TypeScript, Vite y Tailwind.
- **Backend:** Django, Django REST Framework y GeoDjango.
- **Base de datos:** SQLite + SpatiaLite en local.
- **Mapa:** Leaflet y OpenStreetMap.

## Cómo ejecutarlo

Hace falta tener Node.js y Python instalados. El backend también necesita GDAL/GEOS y SpatiaLite.

### 1. Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver 8000
```

En Windows también puedes usar `backend/iniciar.bat`.

- API: http://localhost:8000/api/health/
- Admin: http://localhost:8000/admin/

### 2. Frontend

En otra terminal:

```bash
cd frontend
npm install
npm run dev
```

La app se abre en http://localhost:5173.

En Windows también puedes usar `frontend/iniciar.bat`.

## Cuentas de demo

Después de ejecutar `python manage.py seed_demo` puedes entrar con:

- **Cliente:** `cliente@barberapp.dev` / `123456`
- **Barbero:** `barbero@barberapp.dev` / `123456`

El registro desde la app solo crea cuentas de cliente.

## Probar la PWA

Para probar la instalación y el service worker:

```bash
cd frontend
npm run build
npm run preview
```

Y abre http://localhost:4173.

## Nota sobre GDAL/SpatiaLite en Windows

En Windows hace falta descargar GDAL/GEOS y SpatiaLite en `backend/.gdal/` y `backend/.spatialite/`.
Esas carpetas están ignoradas por git. Si al arrancar Django da error de librerías geoespaciales, revisa la configuración local antes de seguir.

## Tests

```bash
cd backend
python manage.py test
```

## Cosas que faltan

- Pagos online.
- Notificaciones.
- Recuperación de contraseña.
- Más pruebas automáticas en frontend.

Es un proyecto de clase, así que todavía tiene cosas mejorables, pero ya se puede usar para hacer una demo completa.
