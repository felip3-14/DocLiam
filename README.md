# Medical Office Assistant API

Backend FastAPI para gestión de consultorio médico con booking de turnos, recordatorios automáticos, y formularios de intake.

## Setup

1. Copiar archivo de entorno:
```bash
cp .env.example .env
```

2. Construir y levantar servicios:
```bash
docker compose up --build
```

3. En otra terminal, ejecutar el worker de RQ para procesar recordatorios:
```bash
docker compose exec api python -m app.rq.worker
```

4. Ejecutar tests:
```bash
docker compose exec api pytest -q
```

## Estructura

- `app/api/` - Endpoints REST
- `app/services/` - Lógica de negocio (booking, audit, messaging, LLM)
- `app/jobs/` - Background jobs (reminders)
- `app/rq/` - Configuración de Redis Queue
- `tests/` - Tests con pytest

## Endpoints

- `POST /doctors` - Crear doctor
- `GET /doctors` - Listar doctores
- `POST /patients` - Crear paciente
- `GET /patients` - Listar pacientes
- `POST /appointments` - Reservar turno
- `GET /appointments` - Listar turnos
- `PATCH /appointments/{id}` - Actualizar turno
- `POST /appointments/{id}/cancel` - Cancelar turno
- `POST /intake/tokens` - Generar token de intake
- `POST /intake/{token}/submit` - Enviar formulario de intake

## Características

- Prevención de conflictos de horarios
- Audit log automático
- Recordatorios con Redis + RQ
- Integración Twilio (SMS/WhatsApp) con modo no-op
- Resumen de intake con LLM (OpenAI o fallback determinista)
