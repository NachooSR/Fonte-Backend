# Audit System

## Descripción

Audit System es un proyecto diseñado para reemplazar el control manual o físico de tareas dentro de una cafetería por un sistema digital.

Actualmente muchas tareas de una sucursal se controlan mediante checklists físicos o procesos manuales. La aplicación busca centralizar esta información y facilitar el seguimiento de cada sucursal.

## Objetivo

El objetivo de la plataforma es permitir un seguimiento simple del estado de cada sucursal.

El sistema debe permitir visualizar:

- El avance de las tareas de cada sucursal.
- El cumplimiento de los checklist.
- El estado de las tareas de mantenimiento.
- Las observaciones realizadas por los gerentes.
- El historial diario de cada sucursal.
- El trabajo realizado por los encargados.

## Usuarios y roles

La aplicación posee distintos tipos de roles:

- Dueño
- Gerente
- Encargado

Cada rol posee diferentes permisos dentro del sistema.

### Dueño

El dueño es el nivel más alto dentro de la aplicación.

Es el responsable de comenzar la carga de la estructura de la empresa.

Puede realizar CRUD de:

- Gerentes.
- Sucursales.

El dueño crea a los gerentes que posteriormente estarán a cargo de una o más sucursales.

También crea las sucursales pertenecientes a la empresa y asigna los gerentes correspondientes.

Puede visualizar:

- Estado de avance de cada sucursal.
- Estadísticas generales.
- Dashboards.
- Comparaciones entre sucursales.
- Actividad realizada por los gerentes.

Ejemplo:

Un dueño podría visualizar que un gerente visitó una determinada sucursal en una fecha y hora específicas.

### Gerente

El gerente administra una o más sucursales.

Es responsable del CRUD de encargados y de asignarlos a la sucursal correspondiente.

También puede configurar qué tareas pertenecen a cada sucursal.

Esto permite que diferentes sucursales tengan distintos checklist.

Ejemplo:

Si una sucursal no posee baño, las tareas relacionadas con baños no deberían formar parte de su checklist.

El gerente puede:

- Asignar tareas a sucursales.
- Activar o desactivar tareas.
- Configurar los checklist.
- Visualizar el estado de sus sucursales.
- Visualizar tareas completadas.
- Dejar observaciones.
- Marcar tareas como `in_review` cuando detecte un problema.

Una tarea puede permanecer en revisión hasta que la observación haya sido resuelta.

### Encargado

El encargado pertenece a una única sucursal.

Cuando utiliza la aplicación puede visualizar las tareas correspondientes a su sucursal.

Puede:

- Ver tareas diarias.
- Ver tareas de cierre.
- Marcar tareas como realizadas.
- Visualizar observaciones realizadas por el gerente.
- Consultar tareas de mantenimiento.
- Ver si un mantenimiento está al día, próximo a vencer o vencido.

## Funcionalidades

Las funcionalidades disponibles dependen del rol del usuario.

Todos los usuarios pueden iniciar sesión.

No existe registro público de usuarios.

Los usuarios son creados por otros usuarios con permisos suficientes dentro de la jerarquía.

La aplicación permite:

- Gestionar usuarios.
- Gestionar sucursales.
- Gestionar tareas.
- Asignar tareas a sucursales.
- Construir checklist diferentes para cada sucursal.
- Registrar tareas completadas.
- Registrar qué usuario realizó cada tarea.
- Gestionar tareas de mantenimiento.
- Mostrar mantenimientos próximos a vencer.
- Mostrar mantenimientos vencidos.
- Guardar registros diarios.
- Mostrar estadísticas.
- Generar dashboards.
- Permitir observaciones y estados de revisión.

## Reglas de negocio

La aplicación debe respetar siempre los permisos correspondientes al rol de cada usuario.

### Encargado

Un encargado:

- No puede crear usuarios.
- No puede administrar sucursales.
- No puede visualizar información de otras sucursales.
- Solo puede completar tareas de la sucursal a la cual pertenece.

### Gerente

Un gerente:

- Puede administrar encargados.
- Puede administrar las tareas de las sucursales que tiene asignadas.
- Puede visualizar el estado de sus sucursales.
- No puede marcar tareas operativas como completadas.
- Puede crear observaciones.
- Puede colocar tareas en estado `in_review`.

### Dueño

El dueño puede:

- Administrar gerentes.
- Administrar sucursales.
- Visualizar información general de las sucursales.

### Matriz de creación de usuarios

La creación de usuarios no es pública y requiere una identidad autenticada.

- El dueño puede crear usuarios con rol `manager`.
- El gerente puede crear usuarios con rol `employee` únicamente para una sucursal que administra.
- El encargado no puede crear usuarios.
- Ningún usuario puede crear un nuevo dueño mediante el endpoint habitual.
- Los gerentes se asignan a sucursales desde la configuración de `Store`, no mediante `User.id_store`.

El backend debe obtener el rol del actor desde su identidad autenticada. Los valores `id_role` e `id_store` enviados por el cliente describen el usuario solicitado, pero no demuestran permisos.

### Seguridad de datos

La aplicación no debe exponer información sensible.

Por ejemplo:

- Las contraseñas nunca deben devolverse mediante la API.
- Los usuarios solo pueden acceder a información permitida por su rol.
- Las contraseñas deben almacenarse hasheadas.

## Modelos / entidades principales

### User

Representa a los usuarios del sistema.

#### id_user

Primary Key del usuario.

#### id_role

Foreign Key hacia la tabla `role`.

Permite conocer qué rol posee el usuario y qué acciones puede realizar.

#### id_store

Representa la sucursal en la cual trabaja el usuario.

Este campo depende del rol.

Si el usuario es encargado, contiene la sucursal donde trabaja.

Si el usuario es gerente o dueño, puede ser `NULL`.

Las relaciones con gerentes y dueños se manejan desde la tabla `store`.

#### name

Nombre del usuario.

#### last_name

Apellido del usuario.

#### email

Email del usuario.

Debe ser único.

#### phone_number

Número de teléfono del usuario.

Debe ser único.

Se almacena como `String` porque no representa un valor con el cual se realizarán operaciones matemáticas.

#### hashed_password

Contraseña hasheada del usuario.

La contraseña original nunca debe almacenarse directamente.

---

### Role

Representa los roles existentes dentro del sistema.

#### id_role

Primary Key.

#### name

Nombre del rol.

Debe ser único.

Ejemplos:

- owner
- manager
- employee

---

### Sector

Representa los sectores a los cuales puede pertenecer una tarea.

#### id_sector

Primary Key.

#### name

Nombre del sector.

Ejemplos:

- Cocina
- Salón
- Baños

---

### Task

Representa una tarea disponible dentro del sistema.

#### id_task

Primary Key.

#### id_sector

Foreign Key hacia el sector al cual pertenece la tarea.

#### name

Nombre de la tarea.

#### type

Tipo de tarea.

Puede tomar valores como:

- `DAILY`
- `CLOSE`
- `MAINTENANCE`

#### photo_required

Indica si la tarea requiere evidencia fotográfica.

Se encuentra asociada a la definición de la tarea porque expresa una regla de configuración.

La imagen concreta debe guardarse como evidencia de una realización concreta mediante `TaskEvidence`, no dentro de `Task`.

Esta configuración puede moverse en el futuro a `BranchChecklist` si se necesita que una misma tarea requiera foto solamente en determinadas sucursales.

---

### Store

Representa una sucursal.

#### id_store

Primary Key.

#### id_manager

Foreign Key hacia el usuario gerente responsable de la sucursal.

#### id_owner

Foreign Key hacia el usuario dueño de la sucursal.

#### name

Nombre de la sucursal.

#### address

Dirección de la sucursal.

Debe ser única.

#### opening_time

Horario de apertura.

#### closing_time

Horario de cierre.

---

### Maintenance

Representa la configuración de una tarea de mantenimiento para una sucursal.

#### id_maintenance

Primary Key.

#### id_store

Sucursal a la cual pertenece el mantenimiento.

#### id_task

Tarea asociada al mantenimiento.

#### day_frequency

Cantidad de días entre cada realización del mantenimiento.

Es configurable.

#### last_time

Última fecha en la que se realizó el mantenimiento.

---

### MaintenanceRecord

Guarda el historial de mantenimientos realizados.

#### id_maintenance_record

Primary Key.

#### id_maintenance

Foreign Key hacia el mantenimiento correspondiente.

#### id_user

Usuario que marcó el mantenimiento como completado.

#### date

Fecha en la cual fue realizado.

#### observation

Observación relacionada con el mantenimiento.

---

### TaskStatus

Representa el estado de una tarea dentro de un registro de checklist.

Cada tarea correspondiente a un checklist diario queda asociada a un `ChecklistRecord`.

#### id_task_status

Primary Key.

#### id_checklist_record

Foreign Key hacia el registro del checklist correspondiente.

#### id_task

Tarea registrada.

#### id_user

Usuario que realizó la tarea.

Puede ser `NULL` mientras la tarea se encuentre pendiente porque todavía no existe un usuario que la haya realizado.

Cuando una tarea se marca como `done`, la aplicación debe registrar el usuario que la completó.

#### status

Estado de la tarea.

Posibles valores:

- `done`
- `pending`
- `in_review`

#### observation

Observación realizada sobre la tarea.

---

### TaskEvidence

Representa una imagen presentada como evidencia de una realización concreta de una tarea.

La base de datos guarda una referencia al archivo y sus metadatos mínimos, no el contenido binario de la imagen.

Una realización puede tener cero, una o varias evidencias. Si la tarea posee `photo_required = true`, la aplicación debe exigir al menos una evidencia antes de permitir el estado `done`.

#### id_task_evidence

Primary Key.

#### id_task_status

Foreign Key hacia la realización de la tarea a la cual pertenece la evidencia.

#### storage_key

Identificador único utilizado para localizar el archivo en el sistema de almacenamiento.

#### original_filename

Nombre original informado al cargar el archivo. Es opcional y no se utiliza como identificador de almacenamiento.

#### content_type

Tipo de contenido declarado para el archivo, por ejemplo `image/jpeg` o `image/png`.

#### created_at

Fecha y hora en que se registró la evidencia.

---

### ChecklistRecord

Representa el registro de un checklist correspondiente a una determinada fecha.

Contiene el estado final de las tareas de ese checklist.

#### id_checklist_record

Primary Key.

#### id_store

Sucursal a la cual pertenece el registro.

#### percentage

Porcentaje de tareas completadas.

#### date_register

Fecha en la cual se generó el registro.

#### type_checklist

Tipo de checklist registrado.

Por ejemplo:

- Daily
- Close

---

### BranchChecklist

Representa la configuración de tareas que corresponde a cada sucursal.

Permite que diferentes sucursales tengan diferentes tareas.

Cada fila relaciona una sucursal con una tarea.

#### id_branch_checklist

Primary Key.

#### id_store

Sucursal a la cual pertenece la configuración.

#### id_task

Tarea asignada a la sucursal.

#### type_checklist

Indica a qué tipo de checklist pertenece la tarea.

De esta manera se pueden obtener todas las tareas correspondientes a una sucursal y un tipo de checklist determinado.

Por ejemplo:

```text
id_store = 1
type_checklist = DAILY
```

permitiría obtener todas las tareas diarias configuradas para esa sucursal.

## Stack tecnológico

### Backend

- Python.
- FastAPI para construir la API.
- SQLAlchemy como ORM.
- Pydantic para validación y serialización de datos.
- psycopg como driver de PostgreSQL.
- PostgreSQL como base de datos relacional.

### Frontend

- React.

### Organización inicial del backend

El backend se divide por responsabilidades.

#### models

Contiene los modelos SQLAlchemy que representan las tablas de la base de datos.

#### schemas

Contiene los modelos Pydantic utilizados para validar datos de entrada y salida.

#### api / routers

Contiene los endpoints HTTP de la aplicación.

#### services

Contendrá lógica de negocio cuando la complejidad de los endpoints lo requiera.

#### db

Contiene la configuración de conexión con PostgreSQL y el manejo de sesiones.

El frontend y backend se mantienen separados.

## Alcance actual

El MVP incluye inicialmente:

- Login de usuarios previamente creados.
- Gestión de usuarios según jerarquía.
- Gestión de sucursales.
- Gestión de tareas.
- Configuración de tareas por sucursal.
- Checklist diario.
- Checklist de cierre.
- Registro del usuario que completa una tarea.
- Estado de tareas.
- Observaciones.
- Tareas de mantenimiento.
- Avisos de mantenimiento próximo a vencer.
- Avisos de mantenimiento vencido.
- Historial diario por sucursal.
- Visualización del avance de cada sucursal.
- Estadísticas y dashboards básicos.

Inicialmente quedan fuera del alcance:

- Registro público de usuarios.
- Carga y almacenamiento de evidencia fotográfica.
- Aplicación móvil.
- Notificaciones push.
- Integraciones externas.
- Sistemas avanzados de analítica.
- Configuraciones avanzadas que no sean necesarias para validar el funcionamiento principal del sistema.

## Evolución del proyecto

El modelo de datos puede evolucionar durante el desarrollo.

Los cambios futuros en la estructura de la base de datos deberán realizarse mediante migraciones una vez que el proyecto comience a necesitar conservar información existente.
## Filosofía de desarrollo y aprendizaje

Este proyecto se desarrollará con asistencia intensiva de IA, pero no mediante la generación completa de la aplicación en una sola ejecución.

El desarrollo será incremental. El usuario solicitará funcionalidades concretas, por ejemplo:

- Implementar un endpoint específico.
- Agregar una regla de autorización.
- Crear o modificar un schema.
- Incorporar una operación de base de datos.
- Refactorizar una parte concreta del sistema.
- Agregar validaciones, manejo de errores o tests.

La IA puede implementar directamente el código necesario para completar estas tareas, siempre respetando el alcance solicitado y la arquitectura existente.

### Objetivo de aprendizaje

El objetivo educativo principal ya no es aprender en profundidad la sintaxis particular de FastAPI, SQLAlchemy o Pydantic.

El proyecto debe utilizarse como laboratorio para aprender conceptos transferibles de ingeniería y arquitectura de software, tales como:

- Separación de responsabilidades.
- Diseño por capas.
- Límites entre cliente y servidor.
- Contratos de API.
- Validación de entrada y serialización de salida.
- Autenticación y autorización.
- Principio de mínimo privilegio.
- Protección de información sensible.
- Reglas de negocio y dónde deben vivir.
- Integridad y consistencia de datos.
- Constraints de base de datos.
- Transacciones.
- Manejo de errores.
- Acoplamiento y cohesión.
- Dependencias entre componentes.
- Seguridad de endpoints.
- Riesgos de acceso horizontal y vertical.
- Testing y comportamiento observable.
- Decisiones de arquitectura y sus trade-offs.

FastAPI, SQLAlchemy, Pydantic y PostgreSQL siguen siendo herramientas importantes del proyecto, pero las explicaciones educativas deben priorizar el concepto de software que existe detrás de su uso.

### Criterio para código generado

El código generado por IA no debe considerarse correcto únicamente porque funcione.

Cada implementación debe intentar cumplir también con los siguientes criterios:

- Respetar las reglas de negocio definidas en este documento.
- Evitar exponer información que el consumidor no necesita.
- Validar permisos en el servidor y no confiar en el frontend.
- Mantener responsabilidades razonablemente separadas.
- Evitar lógica de negocio innecesariamente acoplada al framework.
- Utilizar la base de datos para proteger invariantes cuando corresponda.
- Manejar explícitamente los casos de error relevantes.
- Mantener el código comprensible y modificable.
- Evitar abstracciones prematuras que no aporten valor al MVP.

### Documentación obligatoria del desarrollo

El repositorio debe mantener dos archivos de seguimiento adicionales:

#### `AVANCE.md`

Es un registro operativo del desarrollo.

Después de cada implementación relevante, la IA debe agregar una entrada breve indicando:

- Qué se implementó o modificó.
- Qué archivos fueron afectados.
- Qué comportamiento nuevo existe.
- Qué decisiones importantes se tomaron.
- Qué quedó pendiente, si corresponde.

Este archivo debe permitir entender rápidamente el estado real del proyecto sin revisar todos los commits o archivos del repositorio.

#### `BACKEND_LEARNING.md`

Es el cuaderno técnico y conceptual del proyecto.

Después de una implementación que introduzca o ejemplifique un concepto importante, la IA debe documentarlo aquí.

La explicación debe centrarse primero en el concepto general y después relacionarlo con la implementación concreta de Audit System.

Por ejemplo, si se implementa un endpoint protegido, la explicación no debe limitarse a enseñar la sintaxis de `Depends`. Debe explicar conceptos como:

- autenticación vs autorización;
- por qué el servidor debe validar permisos;
- qué recurso intenta proteger el endpoint;
- qué ataques o errores evita esa validación;
- cómo se aplica esa decisión en este proyecto.

La sintaxis específica del framework puede mencionarse cuando sea necesaria para entender el código, pero no debe ser el centro de la explicación.

### Principio de implementación incremental

La IA no debe expandir una solicitud pequeña hasta convertirla en una reestructuración completa del sistema salvo que exista una razón técnica importante.

Cuando reciba una tarea concreta debe:

1. Revisar el contexto relevante del repositorio.
2. Identificar las reglas de negocio y permisos involucrados.
3. Implementar únicamente lo necesario para resolver la tarea correctamente.
4. Ejecutar o agregar verificaciones razonables cuando corresponda.
5. Actualizar `AVANCE.md`.
6. Actualizar `BACKEND_LEARNING.md` si la tarea contiene aprendizaje técnico o arquitectónico relevante.

El objetivo es que la aplicación avance funcionalmente mientras el usuario desarrolla criterio técnico para revisar y entender el sistema.

## Principios de seguridad del backend

Además de las reglas específicas de cada rol, todo endpoint debe evaluarse desde el punto de vista de seguridad.

En particular:

- Nunca confiar en IDs, roles o permisos enviados por el frontend como prueba de autorización.
- Obtener la identidad del usuario autenticado desde el mecanismo de autenticación del servidor.
- Verificar no solo qué rol posee el usuario, sino también si tiene acceso al recurso concreto solicitado.
- Evitar vulnerabilidades de autorización por cambio de identificadores, por ejemplo acceder a otra sucursal modificando un `id_store`.
- No devolver hashes de contraseña, secretos, tokens internos ni campos administrativos innecesarios.
- Aplicar validación de entrada aunque el frontend también valide.
- Considerar unicidad, foreign keys y otras invariantes en la base de datos cuando corresponda.
- No revelar detalles internos innecesarios mediante mensajes de error.

Estas reglas deben aplicarse de forma proporcional al MVP, evitando tanto la falta de controles básicos como la sobreingeniería.
