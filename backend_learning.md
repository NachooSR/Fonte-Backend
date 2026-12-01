# Manual progresivo de desarrollo backend

Este es un manual personal para aprender a construir backends desde cero. Está organizado alrededor de conceptos reutilizables en distintos lenguajes, frameworks y productos: análisis del problema, modelado, APIs, persistencia, seguridad, testing y operación.

Audit System aparece únicamente como laboratorio y ejemplo concreto. El manual debe seguir siendo útil aunque mañana el proyecto sea una tienda, un sistema médico o una plataforma educativa.

No es una bitácora del repositorio:

- `AVANCE.md` registra qué se implementó y en qué estado quedó.
- `SPEC.md` define qué debe hacer Audit System.
- Este archivo explica cómo pensar y construir un backend.

## Cómo usar este manual

Los capítulos siguen aproximadamente el orden en que conviene tomar decisiones al comenzar un proyecto:

```text
problema
  → dominio
  → datos
  → arquitectura
  → API
  → persistencia
  → seguridad
  → verificación
  → operación
```

Cada concepto intenta responder:

1. Qué es.
2. Qué problema resuelve.
3. Cuándo se necesita.
4. Cómo funciona conceptualmente.
5. Qué errores son frecuentes.
6. Qué buenas prácticas ayudan.
7. Cómo apareció, si corresponde, en Audit System.

Los temas todavía no practicados pueden figurar como mapa futuro, pero no deben presentarse como conocimientos ya dominados.

## 1. Un backend comienza antes del código

Antes de elegir tablas o endpoints hay que comprender el problema que se quiere resolver.

Audit System reemplaza controles manuales de una cafetería por un sistema que permite configurar tareas por sucursal, registrar su cumplimiento y consultar historial, mantenimiento y observaciones.

Las primeras preguntas no son técnicas:

- ¿Quiénes usan el sistema?
- ¿Qué puede hacer cada tipo de usuario?
- ¿Qué información debe conservarse?
- ¿Qué hechos necesitan historial?
- ¿Qué reglas nunca deberían romperse?
- ¿Qué queda dentro y fuera del MVP?

Estas respuestas viven en `SPEC.md`. La especificación evita que la estructura técnica invente reglas de negocio accidentalmente.

### En Audit System

Los actores principales son:

- **Dueño:** administra gerentes y sucursales y consulta información general.
- **Gerente:** administra encargados y configura las tareas de sus sucursales.
- **Encargado:** consulta y completa tareas de su única sucursal.

De esas reglas surgen decisiones posteriores. Por ejemplo, `User` necesita un rol; una sucursal necesita responsables; y completar una tarea debe dejar registrado qué usuario actuó.

### Para recordar

No se diseña una buena base de datos enumerando pantallas. Primero se identifican actores, recursos, acciones, reglas e historial necesario.

## 2. Modelado de datos: del dominio al esquema relacional

Después de entender el problema se identifican los datos que deben sobrevivir al proceso actual. Una entidad representa algo del dominio que necesita identidad o persistencia propia.

Un proceso útil es:

1. Extraer sustantivos relevantes del problema: usuarios, pedidos, tareas o sucursales.
2. Separar entidades reales de simples atributos.
3. Identificar hechos que necesitan historial, no solo el estado actual.
4. Definir relaciones y cardinalidades.
5. Escribir invariantes: aquello que nunca debería quedar inconsistente.
6. Revisar el diagrama con casos reales y casos límite.

No todo sustantivo merece una tabla y no toda lista requiere una entidad separada. La decisión depende de si necesita identidad, relaciones, comportamiento o evolución independiente.

### Ejemplo en Audit System

Las entidades iniciales son:

```text
Role
User
Store
Sector
Task
BranchChecklist
ChecklistRecord
TaskStatus
Maintenance
MaintenanceRecord
```

No todas representan lo mismo:

- `Role`, `User`, `Store`, `Sector` y `Task` describen estructura relativamente estable.
- `BranchChecklist` configura qué tareas corresponden a cada sucursal.
- `ChecklistRecord`, `TaskStatus` y `MaintenanceRecord` conservan hechos históricos.
- `Maintenance` representa la configuración recurrente de un mantenimiento.

Separar configuración de historial evita sobrescribir el pasado cuando cambia una configuración.

### Diagrama conceptual actual

```text
Role 1 ──────── * User
                    │
                    │ empleado de
                    ▼
Store 1 ──────── * User
  │
  ├── owner   ───── User
  ├── manager ───── User
  │
  ├── * BranchChecklist * ──── 1 Task * ──── 1 Sector
  │
  ├── * ChecklistRecord
  │          │
  │          └── * TaskStatus * ──── 1 Task
  │                         └──────── 0..1 User
  │
  └── * Maintenance ──────────────── 1 Task
              │
              └── * MaintenanceRecord ──── 1 User
```

El diagrama es conceptual: debe contrastarse siempre con las foreign keys y la nulabilidad reales.

### Primary keys

Una primary key identifica una fila sin depender de datos que podrían cambiar. `id_user` identifica al usuario aunque posteriormente cambie su email.

### Foreign keys

Una foreign key representa una relación y protege integridad referencial. `User.id_role` no es solamente un número: debe señalar un `Role` existente.

Si esta garantía existiera únicamente en el frontend o en un endpoint, otra herramienta podría insertar datos inválidos. PostgreSQL es la última barrera para las invariantes estructurales.

### Nulabilidad expresa una regla del dominio

`nullable=False` significa que el dato debe existir en toda fila. No debe elegirse por costumbre.

Un caso detectado es `TaskStatus.id_user`: una tarea pendiente forma parte del registro diario, pero todavía no fue realizada por nadie. Por eso el usuario puede no existir mientras el estado sea `pending`.

La regla más precisa sería:

```text
pending   → id_user puede ser NULL
done      → id_user debe identificar a quien completó la tarea
in_review → debe definirse si conserva al autor de la realización
```

Hacer nullable la columna permite representar `pending`, pero la condición completa también necesita lógica de negocio y posiblemente una constraint apropiada.

En la implementación actual se amplió el conjunto de estados representables mediante una migración: antes toda fila exigía usuario; ahora una fila pendiente puede existir sin atribuir una acción que todavía no ocurrió. La regla complementaria —una tarea `done` debe tener usuario— queda pendiente para la operación que realice esa transición.

### Configuración no es evidencia

`Task.photo_required` responde si una clase de tarea exige foto. No debe contener la foto de una realización concreta.

```text
Task.photo_required
       ↓ regla
TaskStatus de un checklist concreto
       ↓ evidencia
TaskEvidence o referencia a archivo
```

La implementación eligió una entidad separada `TaskEvidence`. Esto permite varias imágenes y conserva metadatos sin agregar columnas de archivo a cada estado. El trade-off es una tabla y una relación adicionales.

La base guarda `storage_key`, nombre original, tipo de contenido y fecha de registro. `storage_key` identifica dónde encontrar el archivo; el binario deberá vivir en un sistema de almacenamiento. Separar metadata y contenido evita aumentar innecesariamente las filas operativas y permite cambiar el proveedor de almacenamiento sin redefinir qué es una evidencia.

El tipo MIME declarado es información útil, pero no prueba que el contenido sea realmente una imagen. Cuando se implemente la carga, el servidor deberá limitar tamaño y formatos, generar el identificador de almacenamiento y validar el contenido sin confiar únicamente en el nombre o en datos enviados por el cliente.

La regla `photo_required = true → al menos una evidencia antes de done` cruza `Task` y `TaskEvidence`. Una constraint simple de una única tabla no puede expresarla completamente. La operación de negocio deberá comprobarla dentro de la misma transacción que cambia el estado.

### Ciclo entre usuarios y sucursales

Actualmente existen referencias en ambas direcciones:

```text
users.id_store → stores.id_store
stores.id_owner / stores.id_manager → users.id_user
```

El dominio explica por qué existe, pero técnicamente complica el orden de creación y eliminación de tablas. Alembic ya lo detectó. Que una relación sea comprensible no significa que su implementación no tenga trade-offs.

### Para recordar

Una columna nullable, una foreign key o una tabla intermedia son decisiones sobre estados válidos del negocio, no simples detalles del ORM.

## 3. ORM: traducir entre objetos y tablas

Una vez diagramadas las tablas, SQLAlchemy permite representarlas mediante clases Python.

Los modelos se encuentran en `app/models`. Cada clase que hereda de `Base` aporta una tabla a `Base.metadata`.

```text
Clase Python       ↔ tabla
atributo Column    ↔ columna
objeto             ↔ fila
ForeignKey         ↔ integridad referencial
relationship       ↔ navegación entre objetos
```

### Columnas y relaciones

Las columnas describen persistencia: tipo, primary key, nulabilidad y restricciones. Una `ForeignKey` produce una restricción real en PostgreSQL cuando el esquema se crea mediante una migración.

`relationship()` ayuda a navegar objetos, por ejemplo `user.role` y `role.users`. No crea por sí misma la foreign key.

### Relaciones bidireccionales

Los extremos de `back_populates` deben nombrarse exactamente:

```text
Maintenance.task ↔ Task.maintenance
ChecklistRecord.store ↔ Store.checklist_records
```

Un error de escritura puede permanecer oculto mientras solo se ejecuta SQL textual. Aparece cuando SQLAlchemy configura los mappers para construir entidades.

### Registro de modelos

`app.models.__init__` importa todos los modelos para registrarlos en la misma metadata. Así SQLAlchemy y Alembic pueden conocer el mapa completo.

### Para recordar

El ORM no elimina la necesidad de comprender SQL. Traduce entre objetos y un modelo relacional que sigue teniendo constraints, joins, transacciones y costos de consulta.

## 4. Arquitectura y separación de responsabilidades

El código se divide por responsabilidades:

```text
app/
├── api/routers/       capa HTTP
├── core/              seguridad y configuración transversal
├── db/                conexión y sesiones
├── dependencies/      recursos reutilizables por request
├── models/            persistencia SQLAlchemy
├── schemas/           contratos de entrada y salida
└── services/          reglas de negocio cuando lo justifiquen
```

La separación busca cohesión:

- Un cambio en una tabla afecta modelos y una migración.
- Un cambio en el JSON público afecta schemas.
- Un cambio de URL o código HTTP afecta el router.
- Una regla compleja reutilizada por distintas entradas puede justificar un servicio.

La carpeta `services` puede permanecer vacía. Crear capas antes de tener un problema concreto agrega abstracción sin beneficio.

### Para recordar

Separar responsabilidades no significa crear la mayor cantidad posible de carpetas. Una abstracción es útil cuando concentra una razón real de cambio.

## 5. Configuración y acceso a una base de datos

`app/db/database.py` construye estas piezas:

```text
variables de entorno
       ↓
URL de conexión
       ↓
Engine
       ↓
SessionLocal
```

### Variables de entorno

Las credenciales no deben escribirse en el código ni en `alembic.ini`. `.env` permite configurarlas localmente y `.gitignore` evita versionarlas accidentalmente.

### Engine

El engine sabe cómo conectarse mediante psycopg y administra conexiones. No es una sesión HTTP ni una transacción particular.

### Session y dependency

Una `Session` es una unidad de trabajo del ORM. Mantiene objetos, coordina SQL y participa en una transacción.

`get_db` controla su ciclo de vida:

```text
crear Session
    ↓
yield al endpoint
    ↓
ejecutar request
    ↓
finally: cerrar Session
```

El `finally` libera el recurso incluso si ocurre un error. `yield` no confirma cambios automáticamente: `commit` y `rollback` siguen siendo decisiones explícitas.

### Para recordar

Los recursos externos necesitan un ciclo de vida definido. El mismo principio se aplica a archivos, locks y conexiones en otros lenguajes.

## 6. Diseñar una API HTTP y REST

Una API HTTP expone recursos y operaciones mediante un contrato observable: método, URL, headers, body, respuesta y códigos de estado.

REST no significa solamente usar JSON. Una API orientada a recursos suele expresar sustantivos en las URLs y utilizar los métodos HTTP para comunicar intención:

```text
GET     leer
POST    crear o iniciar una operación
PUT     reemplazar un recurso completo
PATCH   modificar parcialmente
DELETE  eliminar
```

La elección debe respetar semántica e idempotencia. Una operación idempotente produce el mismo estado final aunque se repita; por ejemplo, leer con `GET` no debería modificar información.

### Ejemplo en Audit System

`app/main.py` crea FastAPI y registra routers mediante `include_router`.

Su responsabilidad es ensamblar la aplicación, no ejecutar diagnósticos ni modificar tablas durante un import.

Antes de Alembic, `main.py` ejecutaba una consulta de prueba y `Base.metadata.create_all()`. Eso mezclaba iniciar la API, comprobar infraestructura y administrar el esquema. Ahora las migraciones evolucionan la base mediante comandos explícitos.

### Routers y endpoints

Un router agrupa operaciones relacionadas:

```text
/roles → roles.router
/users → users.router
```

Cada endpoint combina método y ruta:

```text
POST /users/            crear usuario
GET  /users/            listar usuarios
GET  /users/{id_user}   obtener usuario concreto
```

### Para recordar

Una ruta es una interfaz pública. Método, URL, entrada, salida, errores y permisos forman un contrato con los clientes.

El diseño no termina cuando la ruta “funciona”. También debe responder quién puede usarla, sobre qué recursos, qué estados produce y qué errores son parte del contrato.

## 7. Validación y serialización: contratos distintos de las tablas

Los modelos SQLAlchemy describen persistencia. Los schemas Pydantic describen qué acepta y devuelve la API.

```text
UserCreate
  datos que el cliente puede enviar
  incluye password
  no incluye id_user

UserResponse
  datos que el servidor puede publicar
  incluye id_user
  no incluye password ni hashed_password
```

### Entrada como frontera de confianza

Todo dato recibido del cliente es no confiable. Pydantic comprueba forma, tipos y restricciones básicas antes de ejecutar el endpoint.

`EmailStr` valida la estructura del email. `Field` limita longitudes. Que `id_role` sea un entero no demuestra que exista ni que el actor pueda asignarlo: formato, existencia y autorización son validaciones diferentes.

### Salida y mínimo privilegio de datos

`response_model` valida y filtra lo que sale. Aunque `User` contenga `hashed_password`, `UserResponse` no lo publica.

`from_attributes=True` permite leer atributos del objeto ORM en lugar de exigir un diccionario.

### Para recordar

Los contratos de entrada responden qué puede pedir el cliente. Los de salida responden qué necesita conocer. No deben copiar automáticamente todas las columnas internas.

## 8. ORM y SQL: consultar datos con intención explícita

El endpoint de roles reemplazó `SELECT 1` por una consulta ORM real:

```text
select(Role) → Session → PostgreSQL → Result → objetos Role
```

`SELECT 1` comprobaba conectividad, pero no que modelos, relaciones y schemas funcionaran juntos.

### Colección y recurso individual

```text
GET /users/           → cero, uno o muchos usuarios
GET /users/{id_user}  → cero o un usuario concreto
```

Una colección vacía responde normalmente `200 OK` con `[]`. Un recurso concreto inexistente responde `404 Not Found`.

### Resultados de SQLAlchemy

- `.all()` obtiene una colección.
- `.one()` exige exactamente una fila y lanza una excepción en otro caso.
- `.one_or_none()` permite una fila o ninguna.
- `Session.get(User, id)` expresa una búsqueda por primary key.

La elección debe representar la cardinalidad esperada.

### Path parameters y debugging

En `/users/{id_user}`, el nombre entre llaves debe coincidir con el argumento. Si no coincide, FastAPI puede interpretarlo como query parameter y responder `422`.

`/users/abc` produce `422` porque `abc` no puede validarse como entero. `/users/999` es válido, pero devuelve `404` si no existe la fila.

El body de un `422` incluye `loc`, que indica si el problema está en `path`, `query` o `body`. Leerlo permite ubicar la capa del error antes de modificar código.

### Para recordar

El código HTTP forma parte del significado: `422` expresa entrada inválida; `404`, ausencia del recurso; `200`, una lectura válida.

## 9. Escrituras, invariantes y transacciones

El recorrido de `POST /users/` es:

```text
Request JSON
  → UserCreate valida
  → get_db entrega Session
  → se comprueban rol, sucursal y duplicados
  → se hashea la contraseña
  → se construye User
  → add
  → commit
  → refresh
  → UserResponse filtra
  → Response 201
```

### Referencias y duplicados

El servidor comprueba que el rol y la sucursal opcional existan. Esto mejora el error, pero no reemplaza las foreign keys.

Consultar previamente email y teléfono permite responder `409 Conflict`. Tampoco reemplaza `UNIQUE`: dos requests concurrentes podrían superar la consulta al mismo tiempo, y PostgreSQL debe conservar la invariante.

### Estados y transacción

```text
User(...)       objeto Python transitorio
db.add(user)    objeto pendiente
flush           INSERT enviado
commit          transacción confirmada
refresh         objeto actualizado desde PostgreSQL
```

Si PostgreSQL rechaza el cambio con `IntegrityError`, debe ejecutarse `rollback()` porque la transacción queda fallida.

No corresponde capturar todas las excepciones. Solo se manejan aquellas para las que la API puede producir una respuesta útil.

### Códigos relevantes

- `201 Created`: usuario creado.
- `404 Not Found`: rol o sucursal inexistentes.
- `409 Conflict`: conflicto de integridad.
- `422 Unprocessable Entity`: entrada inválida.
- `500 Internal Server Error`: error inesperado.

### Para recordar

Una escritura no es solo crear un objeto. Es una transacción que debe conservar invariantes incluso frente a errores y concurrencia.

## 10. Hashing y protección de datos sensibles

El cliente envía `password`, pero la tabla almacena `hashed_password`.

Hashing no es cifrado. No está diseñado para recuperar el valor original. Durante un login se procesa la contraseña candidata y se compara el resultado.

La implementación actual usa PBKDF2-HMAC-SHA256 con:

- salt aleatorio generado con `secrets`;
- múltiples iteraciones para encarecer ataques;
- algoritmo, iteraciones, salt y hash codificados juntos.

El salt evita que contraseñas iguales produzcan valores almacenados iguales. No necesita ser secreto.

PBKDF2 de la biblioteca estándar evitó una dependencia inicial. Al implementar autenticación completa deberá evaluarse una librería especializada y Argon2.

Ni la contraseña ni su hash deben aparecer en responses o logs. Un hash filtrado permite ataques offline.

### Para recordar

Proteger secretos también implica limitar quién los recibe, dónde se almacenan y dónde pueden aparecer accidentalmente.

## 11. Autenticación, autorización y límites de confianza

La autenticación responde **quién es el actor**. La autorización responde **qué puede hacer sobre este recurso concreto**. Son decisiones separadas: una identidad válida no concede automáticamente permiso para cualquier operación.

### Credenciales, sesión lógica y token

Un flujo de autenticación basado en token funciona conceptualmente así:

```text
email + contraseña
  → buscar identidad
  → verificar hash
  → emitir token firmado y limitado en tiempo
  → cliente presenta token en requests posteriores
  → servidor verifica firma y vencimiento
  → servidor recupera al usuario actual
```

La contraseña se presenta solamente para iniciar la sesión lógica. El token evita reenviarla en cada request y representa que el servidor autenticó una identidad anteriormente.

### JWT

JWT es un formato de token compuesto por header, payload y firma. El payload puede leerse sin conocer la clave: un JWT firmado no está cifrado. Por eso no debe contener contraseñas, secretos ni datos personales innecesarios.

El claim `sub` identifica al sujeto; en esta implementación contiene el ID del usuario. `iat` registra cuándo se emitió y `exp` limita hasta cuándo es válido.

La firma permite detectar modificaciones. El servidor acepta únicamente el algoritmo configurado y usa `JWT_SECRET_KEY`, almacenada fuera del repositorio. Una clave ausente o corta se trata como un error de configuración, no se reemplaza con un valor inseguro predeterminado.

Un token firmado puede seguir siendo válido hasta `exp` aunque el usuario cierre sesión. Tokens cortos reducen esa ventana; revocación y refresh tokens agregan control pero también estado y complejidad. Se postergan hasta que el MVP los necesite.

### Respuestas de autenticación

Credenciales incorrectas producen `401 Unauthorized` con un mensaje genérico. No indicar si falló el email o la contraseña reduce la información disponible para enumerar cuentas.

Un bearer token inválido, vencido, mal firmado o perteneciente a un usuario que ya no existe también produce `401`. La dependencia confirma al usuario en la base: no confía indefinidamente en que el ID del token continúe siendo válido.

### Autorización por rol y por recurso

Tampoco alcanza con recibir un `id_role` o `id_store`: el cliente controla esos datos y puede modificarlos. El servidor obtiene el rol del actor desde el usuario autenticado y trata los IDs del body como recursos solicitados, no como prueba de autoridad.

La matriz implementada para crear usuarios es:

```text
owner    → manager
manager  → employee de una sucursal administrada por ese manager
employee → nadie
```

Nadie crea dueños mediante el endpoint habitual. El dueño crea gerentes sin `User.id_store`; la relación gerente–sucursal se configura en `Store`.

Comprobar solamente la matriz previene escalamiento vertical, por ejemplo un gerente creando un dueño. Comprobar además que la sucursal pertenezca al gerente previene acceso horizontal, por ejemplo modificar `id_store` para actuar sobre otra sucursal.

Una acción autenticada pero prohibida produce `403 Forbidden`. Para una sucursal fuera del alcance se utiliza un mensaje que no confirma si el recurso existe, reduciendo exposición innecesaria.

### Separar política y transporte

La tabla de combinaciones permitidas vive en una función independiente del router. Esto permite probar la regla sin construir una request HTTP y concentra el lugar que debe cambiar si evoluciona la jerarquía.

El router conserva las responsabilidades ligadas a HTTP, sesión y carga de recursos. No se creó una capa extensa de servicios: se extrajo únicamente una política con valor propio y múltiples casos de seguridad.

### Verificación

La política se prueba recorriendo todas las combinaciones de roles, no solo los casos permitidos. Las pruebas HTTP cubren request sin token, encargado prohibido, dueño permitido y gerente actuando fuera de su alcance. Las pruebas de seguridad verifican hash, contraseña incorrecta y conservación de identidad en el token.

Los tests usan un secreto temporal y dependencias reemplazadas; no insertan usuarios reales. Todavía será necesaria una prueba de integración con PostgreSQL para verificar el flujo completo en un entorno controlado.

### Orden de bootstrap

```text
roles base
  → primer dueño sin sucursal
  → gerentes
  → sucursales con dueño y gerente
  → encargados asociados a sucursal
```

Los roles `owner`, `manager` y `employee` son datos estructurales y se cargan mediante una migración idempotente. La creación controlada del primer dueño todavía debe diseñarse. Un endpoint público permanente no es una solución aceptable.

### Para recordar

Nunca se demuestra autorización enviando un rol o ID. El backend establece identidad, deriva permisos desde información confiable y valida el alcance sobre el recurso concreto.

## 12. Migraciones: evolucionar el esquema sin perder historia

Cambiar una clase SQLAlchemy no modifica de forma segura una tabla existente. Las migraciones registran cómo llevar el esquema desde una versión conocida hacia la siguiente.

```text
Modelos SQLAlchemy → estado esperado
Migraciones        → pasos versionados
PostgreSQL         → estado real y datos
```

### Alembic

Alembic organiza revisiones enlazadas:

```text
baseline → revisión A → revisión B → head
```

Cada revisión define `upgrade()`, `downgrade()`, su identificador y la revisión anterior. PostgreSQL guarda la versión aplicada en `alembic_version`.

### Baseline actual

Alembic se incorporó cuando ya existían las diez tablas. La comparación con `Base.metadata` no encontró diferencias, por lo que se creó el baseline vacío `57ed50d0458e` y se registró con `stamp head`.

`stamp` declara una versión sin ejecutar operaciones. Fue correcto porque la base ya coincidía; usarlo para ocultar migraciones pendientes dejaría el historial mintiendo.

El baseline vacío todavía no construye todas las tablas en una base nueva. Antes de agregar nuevos entornos debe prepararse una migración inicial reproducible y resolver el ciclo `users ↔ stores`.

La primera revisión posterior al baseline fue `771c863139aa`. Creó `task_evidences` y cambió `task_statuses.id_user` de `NOT NULL` a nullable. Antes de aplicarla se inspeccionó que autogenerate no propusiera eliminaciones ni cambios ajenos; después se verificaron columnas, foreign key, unicidad, revisión actual y ausencia de diferencias pendientes.

El downgrade intenta recuperar `NOT NULL`. Si ya existen tareas pendientes con `id_user = NULL`, PostgreSQL lo rechazará. Esa falla protege la invariante anterior y obliga a decidir qué hacer con los datos; una migración no debería borrar filas ni inventar usuarios silenciosamente para poder retroceder.

### Autogenerate no comprende el negocio

`alembic revision --autogenerate` compara metadata con PostgreSQL y propone operaciones. La revisión debe inspeccionarse: un cambio de nombre puede parecer un `DROP` y un `ADD`, con riesgo de perder datos.

El flujo adoptado es:

```text
1. Definir la decisión y la invariante.
2. Modificar el modelo.
3. Generar la revisión.
4. Revisar upgrade y downgrade.
5. Ajustar si es necesario.
6. Aplicar con upgrade head.
7. Verificar esquema y comportamiento.
```

### Comandos principales

- `alembic current`: versión aplicada.
- `alembic heads`: última revisión disponible.
- `alembic check`: detecta diferencias pendientes.
- `alembic revision --autogenerate`: propone una revisión.
- `alembic upgrade head`: aplica revisiones.
- `alembic downgrade -1`: retrocede una revisión si es seguro.
- `alembic stamp`: registra una versión sin ejecutar cambios.

### Para recordar

El modelo declara dónde queremos estar. La migración explica cómo llegar sin perder el historial ni romper datos existentes.

## 13. Razonar el recorrido completo de una request

Una lectura atraviesa:

```text
Cliente
  → HTTP
  → FastAPI
  → Router
  → validación de entrada
  → Dependency get_db
  → Session
  → SQLAlchemy
  → psycopg
  → PostgreSQL
  → objeto ORM
  → schema de respuesta
  → JSON
  → Response HTTP
```

Una escritura agrega:

```text
reglas previas
  → objetos pendientes
  → flush
  → constraints
  → commit o rollback
  → respuesta filtrada
```

Este mapa ayuda a localizar errores por capa en lugar de cambiar código al azar.

## 14. Testing: verificar comportamiento, no implementación

### Qué es

Un test automatizado ejecuta el sistema con entradas conocidas y comprueba resultados observables. Su objetivo no es demostrar ausencia total de errores, sino detectar regresiones y documentar expectativas ejecutables.

### Qué problema resuelve

Sin tests, cada cambio obliga a recordar y repetir manualmente todos los casos importantes. A medida que crece el sistema, esa estrategia deja de ser confiable.

Conviene distinguir:

- **Tests unitarios:** aíslan una regla o función pequeña.
- **Tests de integración:** verifican la colaboración con base de datos u otros componentes.
- **Tests de API:** ejercitan requests, responses, códigos y contratos.
- **Tests end-to-end:** recorren el sistema desde una interfaz externa completa.

No todo necesita el mismo tipo de test. Una regla de permisos merece casos focalizados; una migración necesita verificarse sobre un esquema representativo.

### Casos importantes para un endpoint protegido

- Operación válida.
- Request sin autenticación.
- Rol insuficiente.
- Rol correcto intentando acceder a un recurso ajeno.
- Recurso inexistente.
- Entrada inválida.
- Conflicto de integridad.

### Errores comunes

- Probar detalles internos en vez del comportamiento público.
- Usar mocks para todo y nunca comprobar la integración real.
- Compartir datos entre tests y volverlos dependientes del orden.
- Afirmar que una funcionalidad está probada cuando solo se importó el módulo.

### En Audit System

Todavía no existe una suite automatizada. Hasta incorporarla, las verificaciones ejecutadas deben describirse con precisión en `AVANCE.md`, sin confundir importación, prueba manual y test automatizado.

### Para recordar

Un buen test protege una conducta que importa y falla por una razón comprensible cuando esa conducta cambia.

## 15. Debugging, tracebacks y manejo de errores

### Qué es

Debuggear es reducir sistemáticamente la distancia entre un síntoma observado y su causa. No consiste en cambiar líneas al azar hasta que el error desaparezca.

Un proceso reusable es:

1. Reproducir el problema.
2. Registrar entrada, salida y contexto.
3. Identificar en qué capa aparece.
4. Leer el mensaje completo y el traceback desde el final hacia el origen.
5. Formular una hipótesis concreta.
6. Diseñar una comprobación que pueda refutarla.
7. Corregir la causa.
8. Verificar el caso original y posibles regresiones.

### Errores esperables e inesperados

Una API debe convertir errores esperables del dominio en respuestas útiles: recurso inexistente, input inválido, falta de autenticación, falta de autorización o conflicto.

No debe capturar indiscriminadamente toda excepción. Un bug convertido en `400` o `409` queda oculto y engaña tanto al cliente como al equipo.

### Ejemplo en Audit System

Un `422` al consultar un usuario reveló que el nombre del path parameter no coincidía con el argumento de la función. La propiedad `loc` de la respuesta indicó que FastAPI estaba buscando el dato en `query`, lo cual permitió ubicar el problema antes de cambiar la consulta SQL.

### Para recordar

El mensaje de error es evidencia. Primero hay que determinar qué capa lo produjo; después se decide qué código revisar.

## 16. Logging y observabilidad

### Qué es

Logging es registrar eventos relevantes producidos por la aplicación. Observabilidad es la capacidad de entender el estado interno de un sistema a partir de señales externas como logs, métricas y trazas.

### Qué problema resuelve

En producción no suele existir un debugger conectado ni es posible reproducir inmediatamente cada request. Los registros permiten reconstruir qué ocurrió.

Un log útil suele incluir contexto como nivel, momento, operación y un identificador de request. No debe contener contraseñas, tokens, hashes ni datos personales innecesarios.

### Niveles conceptuales

- `DEBUG`: detalle para investigación durante desarrollo.
- `INFO`: eventos normales relevantes.
- `WARNING`: situación anormal recuperable.
- `ERROR`: operación fallida que requiere atención.

`print()` puede ayudar durante una exploración local, pero no ofrece estructura, niveles ni configuración adecuada para operar un sistema.

### En Audit System

Todavía no se implementó una estrategia de logging. Se incorporará cuando exista una necesidad concreta de diagnóstico u operación, evitando agregar infraestructura prematuramente.

### Para recordar

Registrar todo produce ruido y riesgo; registrar demasiado poco vuelve invisible el sistema. La observabilidad debe ayudar a responder preguntas operativas concretas.

## 17. Procesos, puertos y networking

### Proceso y servidor

El código de la aplicación no atiende conexiones por sí solo. Un servidor ASGI como Uvicorn ejecuta la aplicación dentro de un proceso y escucha en una dirección y un puerto.

```text
cliente
  → dirección IP o hostname
  → puerto
  → proceso Uvicorn
  → aplicación ASGI
  → FastAPI
```

`127.0.0.1` permite acceso desde la misma máquina. Escuchar en `0.0.0.0` acepta conexiones dirigidas a cualquiera de las interfaces disponibles, aunque firewalls y redes siguen controlando el acceso real.

Un puerto identifica el servicio dentro de una máquina; no es una medida de autenticación ni autorización.

### Conexión con PostgreSQL

El backend es cliente de PostgreSQL. Host, puerto, credenciales y nombre de base identifican cómo alcanzarlo. Un error de red es distinto de un error SQL o de una validación HTTP.

### Para recordar

Comprender procesos y red permite distinguir “la aplicación no arrancó”, “el servidor no escucha”, “el puerto no es accesible” y “la base rechazó la conexión”.

## 18. Contenedores y deploy

### Docker

Un contenedor empaqueta un proceso con su filesystem y dependencias de ejecución. Una imagen es la plantilla inmutable; un contenedor es una instancia en ejecución.

Docker no reemplaza el diseño de configuración, migraciones o seguridad. Una aplicación dentro de un contenedor todavía necesita variables de entorno, acceso de red, persistencia externa y un proceso de despliegue.

### Deploy

Desplegar significa llevar una versión a un entorno donde será ejecutada. Como mínimo requiere pensar en:

- instalación reproducible de dependencias;
- configuración y secretos;
- aplicación de migraciones;
- orden entre migración y nueva versión del código;
- proceso servidor y reinicios;
- logs y monitoreo;
- backups y recuperación;
- HTTPS y exposición de red.

### En Audit System

Docker y deploy todavía no fueron implementados. `requirements.txt`, `.env`, `.gitignore` y Alembic son primeras piezas de reproducibilidad, pero no constituyen por sí solas un despliegue.

### Para recordar

“Funciona en mi máquina” valida un entorno concreto. Un deploy reproducible exige declarar dependencias, configuración, esquema y forma de ejecutar el proceso.

## 19. Orden recomendado para construir un backend desde cero

Este orden no es una receta rígida, pero reduce decisiones simultáneas:

1. Definir problema, actores, alcance y reglas.
2. Identificar entidades y hechos históricos.
3. Diagramar tablas, cardinalidades, nulabilidad y constraints.
4. Revisar estados imposibles o ambiguos.
5. Crear modelos ORM que representen el diseño relacional.
6. Configurar conexión, engine y sesiones.
7. Incorporar migraciones antes de depender de datos importantes.
8. Crear la aplicación y organizar routers.
9. Diseñar schemas separados de las tablas.
10. Implementar una lectura vertical pequeña.
11. Implementar una escritura con transacción y errores.
12. Establecer bootstrap e identidad autenticada.
13. Agregar autorización por rol y recurso.
14. Incorporar tests de comportamiento y seguridad.
15. Expandir funcionalidades manteniendo migraciones y documentación.

El orden puede variar. Lo importante es que cada paso cierre una necesidad concreta y deje verificable cómo conecta con el anterior.

## Apéndice — Estado del laboratorio Audit System

Audit System tiene actualmente:

- entidades SQLAlchemy del dominio inicial;
- conexión y sesiones PostgreSQL;
- routers de roles y usuarios;
- schemas públicos separados de los modelos;
- lectura de roles y usuarios;
- creación de usuarios con hashing y transacción;
- Alembic configurado con un baseline sobre la base existente.

Los próximos problemas identificados son:

- revisar el ciclo entre `users` y `stores`;
- preparar una migración inicial para una base vacía;
- implementar almacenamiento y carga segura de evidencias;
- exigir usuario y, cuando corresponda, evidencia al completar una tarea;
- proteger las lecturas que todavía son públicas aplicando autorización por recurso.
- configurar el secreto JWT de cada entorno y proteger las lecturas que lo requieran.

La pregunta guía para continuar no debería ser solamente “¿qué endpoint falta?”, sino:

> ¿Qué estado del dominio queremos habilitar, qué invariantes debe conservar y qué actor está autorizado a producirlo?
