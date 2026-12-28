# Noche antes del examen — Hoja de repaso SAA-C03

Lectura objetivo: menos de 20 minutos. Sin relleno.

## Peso de dominios (oficial)

| Dominio | Peso |
|---|---|
| Security | 30% |
| Resilience (Design Resilient Architectures) | 26% |
| Performance (Design High-Performing Architectures) | 24% |
| Cost Optimization | 20% |

Security + Resilience = 56% del examen. Si vas a repasar algo con el tiempo que queda, repasa eso.

---

## Los 4 temas débiles — memorizar literal

### 1. Aurora: reader endpoint vs "standby" Multi-AZ clásico
- Aurora **NO tiene** un standby clásico no-legible como RDS Multi-AZ instance deployment.
- Usa almacenamiento distribuido compartido + hasta **15 Aurora Replicas**.
- El **reader endpoint** balancea lecturas entre las Aurora Replicas disponibles.
- Un failover promueve una réplica a writer (~30s típico). No es "activar un standby".
- Trampa: no confundas con RDS Multi-AZ **DB instance** (standby no legible) ni con RDS Multi-AZ **DB cluster** (readers sí legibles, pero es otra cosa distinta de Aurora).

### 2. SQS FIFO MessageGroupId vs Kinesis partition key
- **SQS FIFO MessageGroupId**: da orden por entidad (por grupo). Grupos distintos se procesan en paralelo; dentro del mismo grupo, orden estricto.
- **Kinesis partition key**: determina a qué **shard** va el registro; el orden se garantiza solo dentro del mismo shard. Escalar capacidad = resharding (split/merge), no es automático ni instantáneo.
- Trampa: "necesito más throughput manteniendo orden por cliente" → en SQS FIFO, usa el customer id como MessageGroupId (no un solo grupo). En Kinesis, el límite de orden y de throughput va atado al shard.

### 3. API Gateway resource policy vs Security Groups
- **Los Security Groups NO aplican a API Gateway** (REST API pública/regional). No existe "SG de API Gateway" para filtrar por IP de un API público.
- Para restringir por IP: **resource policy** con condición `aws:SourceIp` (o `aws:NotSourceIp`).
- Para exponer la API solo dentro de la VPC: **VPC endpoint (PrivateLink)** + resource policy que permita solo ese `aws:SourceVpce` / `aws:SourceVpc`.
- Trampa clásica: la pregunta menciona "security group" como distractor para restringir acceso a una API — descártalo, la respuesta correcta siempre es resource policy (o VPC endpoint policy para acceso privado).

### 4. SCP vs IAM para bloquear root en Organizations
- Las **SCP** pueden restringir root (y cualquier principal) en **cuentas miembro**.
- Las SCP **NUNCA** aplican a la **cuenta de administración (management account)** de la Organization — ni a root ni a nadie ahí.
- Una **política IAM no puede restringir a root** en ninguna cuenta (root no es sujeto de políticas IAM basadas en identidad de esa forma).
- Trampa: si la pregunta pide "bloquear acciones de root en la management account", la respuesta no es SCP ni IAM — es protección operativa (MFA, no usar root, alertas), porque técnicamente no se puede restringir con esas herramientas.

---

## Otros patrones trampa de alto rendimiento (de los cheatsheets del repo)

- **SG es stateful, NACL es stateless**: un NACL que permite tráfico entrante también necesita una regla de salida explícita para el tráfico de retorno (ephemeral ports); el SG no necesita regla de retorno porque trackea la conexión.
- **NAT Gateway es solo saliente**: da internet saliente a instancias privadas, pero no acepta conexiones entrantes no solicitadas. No resuelve requisitos de acceso entrante.
- **Subnet pública ≠ instancia alcanzable**: la ruta a un Internet Gateway hace la subred "pública", pero la instancia también necesita IP pública/EIP y reglas de SG/NACL que permitan el tráfico.
- **S3 Gateway Endpoint**: ruta privada hacia S3 sin pasar por NAT/Internet, pero igual necesitas que la bucket policy, el endpoint policy y el IAM permitan la acción — el endpoint no sustituye permisos.
- **Cola Standard SQS = at-least-once**: puede entregar duplicados; la idempotencia es responsabilidad de la aplicación, no de la cola.
- **DynamoDB GSI = siempre eventual**: no soporta `ConsistentRead` fuerte; si necesitas lectura fuertemente consistente, lee de la tabla base (o LSI), no del GSI.
- **Budgets no es un freno instantáneo**: AWS Budgets notifica con delay; no corta gasto en tiempo real por sí solo — necesitas acciones/automatización explícitas.
- **Read replica asíncrona ≠ sin lag**: si la app necesita read-after-write consistente, una read replica no lo garantiza.

---

## Checklist mental de 10 segundos por pregunta

1. ¿El nombre del servicio en la respuesta es solo un distractor, o realmente cumple el requisito técnico (consistencia, alcance de fallo, cuota, permisos, costo)?
2. ¿Hay un "explicit deny" en juego? Gana siempre sobre un allow.
3. ¿La pregunta mezcla dos conceptos similares (Aurora vs RDS Multi-AZ, FIFO group vs partition key, SG vs resource policy, SCP vs IAM)? Es la trampa más probable.

Suerte mañana.
