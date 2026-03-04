# Docker Compose — API en Python con Postgres y Redis

API REST hecha con Flask que guarda usuarios en PostgreSQL y lleva un contador de visitas en Redis. Corre completamente con Docker Compose.

## Servicios

| Servicio | Descripcion |
|----------|-------------|
| `api`    | Aplicacion Flask en el puerto 8000 |
| `db`     | PostgreSQL 14 |
| `redis`  | Redis 7 (contador de visitas) |

## Configuracion

1. Copia el archivo de variables de entorno y llena tus datos:
   ```
   cp .env.example .env
   ```
2. Levanta todos los servicios:
   ```
   docker compose up --build
   ```

## Endpoints

| Metodo | Ruta | Descripcion |
|--------|------|-------------|
| GET | `/` | Lista los endpoints disponibles |
| GET | `/health` | Verifica la conexion a la base de datos y a Redis |
| GET | `/users` | Consulta todos los usuarios registrados |
| POST | `/users` | Registra un nuevo usuario |
| GET | `/visits` | Muestra el total de visitas |

### Registrar un usuario

```
POST /users
Content-Type: application/json

{"name": "Alice"}
```

Respuesta `201`:
```json
{"id": 1, "name": "Alice"}
```

### Consultar usuarios

```
GET /users
```

Respuesta `200`:
```json
{"users": [{"id": 1, "name": "Alice"}], "total": 1}
```

## Notas

- Se registra una visita en cada llamada a `GET /users` y `POST /users`.
- La tabla de la base de datos se crea automaticamente al iniciar; no se necesitan migraciones.
- Los datos de Redis se guardan en un volumen nombrado y sobreviven reinicios del contenedor.

## Probar la aplicacion

**Levantar los servicios**
```powershell
docker compose up --build -d
```

**Ver que los 3 contenedores esten corriendo**
```powershell
docker compose ps
```

**Revisar los logs de la API**
```powershell
docker compose logs api
```

**Verificar que la API, Postgres y Redis esten conectados**
```powershell
(Invoke-WebRequest -Uri http://localhost:8000/health).Content
```

**Registrar un usuario**
```powershell
Invoke-WebRequest -Uri http://localhost:8000/users -Method POST -Headers @{"Content-Type"="application/json"} -Body '{"name": "Pablo"}'
```

**Consultar todos los usuarios**
```powershell
(Invoke-WebRequest -Uri http://localhost:8000/users).Content
```

**Ver el contador de visitas**
```powershell
(Invoke-WebRequest -Uri http://localhost:8000/visits).Content
```

**Bajar los servicios y limpiar volumenes**
```powershell
docker compose down -v
```
