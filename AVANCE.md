# Avance — Audit System

Este archivo registra el estado operativo del proyecto.

Las nuevas implementaciones relevantes deben agregarse cronológicamente indicando qué cambió, archivos afectados, decisiones importantes y pendientes.

> Las entradas futuras deben describir únicamente trabajo realmente implementado y verificado.

## 2026-12-01 — Registro del estado actual en Git

### Implementado
- Se preparó el estado actual del backend, tests, migraciones y documentación para su registro en Git.
- Se revisaron los archivos candidatos para evitar incluir credenciales reales.
- Se ampliaron las exclusiones de Git para variantes de `.env`, entornos virtuales y archivos de claves privadas.

### Archivos principales
- `.gitignore`
- `AVANCE.md`
- Código, tests y migraciones existentes.

### Decisiones
- Los secretos locales permanecen en `.env`, excluido de Git; `.env.example` contiene únicamente configuración de ejemplo.
- Se conserva el comportamiento actual de los endpoints.

### Pendiente
- Proteger las consultas de usuarios en una tarea posterior.
- Hacer reproducible la instalación de la base y mejorar el bootstrap del primer dueño.

## 2026-09-09 — Incorporación de Alembic

### Implementado
- Se instaló y configuró Alembic 1.19.2.
- Alembic usa la URL de PostgreSQL construida desde `.env` y `Base.metadata` de la aplicación.
- Se creó y marcó el baseline `57ed50d0458e` sobre el esquema existente.
- Se retiró `Base.metadata.create_all()` del arranque de FastAPI.
- Se agregaron `requirements.txt` y `.gitignore` para reproducibilidad y protección de archivos locales.

### Archivos principales
- `alembic.ini`
- `migrations/env.py`
- `migrations/versions/57ed50d0458e_baseline_existing_schema.py`
- `app/main.py`
- `requirements.txt`
- `.gitignore`

### Decisiones
- Las credenciales no se escriben en `alembic.ini`; se reutiliza la configuración por variables de entorno.
- El baseline es vacío porque las tablas preexistentes ya coincidían con la metadata.
- Las futuras modificaciones del esquema se realizarán mediante revisiones de Alembic.

### Pendiente
- Crear una migración inicial capaz de construir todo el esquema en una base vacía antes de incorporar nuevos entornos.
- Revisar el ciclo de foreign keys entre `users` y `stores` advertido por Alembic.

## 2026-09-12 — Tareas pendientes y evidencia fotográfica

### Implementado
- `TaskStatus.id_user` ahora acepta `NULL` para representar tareas pendientes sin ejecutor.
- Se agregó `TaskEvidence` para asociar referencias de imágenes a realizaciones concretas.
- Se creó y aplicó la migración `771c863139aa`.
- Se actualizó `SPEC.md` con las nuevas reglas y la entidad de evidencia.

### Archivos principales
- `app/models/task_status.py`
- `app/models/task_evidence.py`
- `app/models/__init__.py`
- `migrations/versions/771c863139aa_allow_pending_tasks_and_add_task_.py`
- `SPEC.md`

### Decisiones
- La definición `Task.photo_required` conserva la regla; las imágenes pertenecen a `TaskEvidence`.
- La base guarda una referencia estable (`storage_key`) y metadatos, no el binario.
- Una realización puede tener varias evidencias.
- La obligación de evidencia al completar se validará en la lógica de negocio y la misma transacción.

### Pendiente
- La funcionalidad de imágenes quedó postergada fuera del MVP actual.
- Exigir un usuario cuando una tarea pase a `done`.

## 2026-09-13 — Autenticación y permisos para crear usuarios

### Implementado
- Se agregó login por email y contraseña en `POST /auth/login`.
- Se incorporaron tokens JWT firmados y con vencimiento.
- `POST /users/` ahora exige un usuario autenticado.
- Se aplicó la matriz dueño → gerente y gerente → encargado.
- El gerente solo puede asignar encargados a sucursales que administra.
- Se agregaron pruebas de hashing, tokens, política y comportamiento HTTP.
- Se cargaron los roles estructurales mediante la migración de datos `071c1fe64dc8`.

### Archivos principales
- `app/api/routers/auth.py`
- `app/api/routers/users.py`
- `app/dependencies/auth.py`
- `app/core/security.py`
- `app/services/user_permissions.py`
- `app/schemas/auth.py`
- `tests/test_security.py`
- `tests/test_auth_endpoint.py`
- `tests/test_user_creation_endpoint.py`
- `migrations/versions/071c1fe64dc8_seed_system_roles.py`

### Decisiones
- La identidad se obtiene del token y se confirma buscando al usuario en PostgreSQL.
- Los IDs enviados por el cliente describen el usuario objetivo, pero no conceden permisos.
- No se crearon endpoints diferentes por cada rol; la política está centralizada y probada.
- El login recibe JSON para no incorporar formularios multipart en esta etapa.
- `PyJWT` es dependencia de ejecución y `httpx2` queda como dependencia de desarrollo.
- La carga y almacenamiento de imágenes permanece fuera del MVP actual.

### Pendiente
- Configurar `JWT_SECRET_KEY` localmente; sin ella no se emiten ni validan tokens.
- Proteger los endpoints de lectura de usuarios y roles según su necesidad real.
- Diseñar un mecanismo de bootstrap para el primer dueño.
- Evaluar revocación o rotación de tokens cuando el MVP lo necesite.


///
Tareas para hacer y practicar
Consultar tu propio usuario: GET /users/me.
Devolver los datos del usuario autenticado, sin recibir su ID desde el cliente y sin exponer el hash. Es una tarea pequeña para practicar cómo conectar identidad y respuesta.

Proteger las consultas de usuarios existentes.
En la última revisión, el listado y la consulta por ID eran públicos. El trabajo sería definir quién puede ver a quién y aplicar esos permisos. Practicarías la diferencia entre estar autenticado y tener acceso a un recurso concreto. Esta es mi prioridad por seguridad.

Crear una sucursal: POST /stores/.
Solo el dueño puede hacerlo. Tendrías que validar los datos, comprobar que el gerente asignado tenga ese rol, obtener el dueño desde la identidad autenticada y manejar una dirección duplicada. Es una buena oportunidad para construir un endpoint completo por tu cuenta.

Consultar las sucursales accesibles para cada usuario.
El dueño consulta las suyas, el gerente las que administra y el encargado la que tiene asignada. Practicarías consultas filtradas por permisos: conocer un ID no debe dar acceso a una sucursal ajena.

Asignar tareas al checklist de una sucursal.
El gerente configura las tareas de las sucursales que administra. Implica validar relaciones, evitar asignaciones duplicadas y distinguir la configuración del checklist de su ejecución diaria. Tiene más piezas, así que lo dejaría para después de sucursales.
///
