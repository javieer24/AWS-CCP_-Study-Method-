# AWS Certified CloudOps Engineer – Associate (SOA-C03)

> Nota de nomenclatura: esta certificación se llamaba "AWS Certified SysOps Administrator
> – Associate" (SOA-C02). SOA-C02 fue retirado el 2025-09-29 y reemplazado por **SOA-C03**,
> renombrado oficialmente **"AWS Certified CloudOps Engineer – Associate"**.

- **Código de examen:** SOA-C03
- **Estado:** en curso. Meta de examen: **20 de marzo de 2027**.
- **Posición en la ruta:** siguiente después de SAA-C03 (aprobada el 29 de diciembre de 2026).
- **Dominios oficiales y pesos:** no confirmados contra el exam guide PDF oficial. Verificar
  antes de usarlos como referencia de estudio.

## Plan de estudio (del 11 de enero al 20 de marzo de 2027)

Ritmo estimado: 6 a 7 horas por semana.

1. **Del 4 al 10 de enero:** entregar el certificado de SAA-C03 a Talento Humano, confirmar
   las condiciones del bono y reclamar el descuento del 50% de AWS para el examen.
2. **Del 11 de enero al 28 de febrero:** estudiar con los labs de Floci de CloudWatch,
   Systems Manager (SSM), CloudFormation y redes.
3. **Del 1 al 19 de marzo:** simulacros. Presentar el examen solo si se obtiene 80% o más
   en dos simulacros seguidos.
4. **20 de marzo de 2027:** examen CloudOps Engineer Associate.

## Regla de preparación

No agendar el examen hasta cumplir: 80% o más en dos simulacros consecutivos del simulador
de SAA-C03 adaptado a temas de operaciones.

## Dominios oficiales y pesos (SOA-C03)

Fuente: [guía oficial SOA-C03 (PDF)](https://docs.aws.amazon.com/pdfs/aws-certification/latest/sysops-administrator-associate-03/sysops-administrator-associate-03.pdf)
y [dominio 1](https://docs.aws.amazon.com/aws-certification/latest/sysops-administrator-associate-03/sysops-administrator-associate-03-domain1.html).

| Dominio | Peso | Estado de verificación |
|---|---|---|
| 1. Monitoreo, logging, análisis, remediación y optimización de rendimiento | 22% | Tarea 1.1 verificada |
| 2. Confiabilidad y continuidad del negocio | 22% | Pendiente verificar tareas |
| 3. Despliegue, aprovisionamiento y automatización | 22% | Pendiente verificar tareas |
| 4. Seguridad y cumplimiento | 16% | Tareas 4.1 y 4.2 verificadas |
| 5. Redes y entrega de contenido | 18% | Pendiente verificar tareas |

Los pesos suman 100%. Esta guía pone más peso en monitoreo, confiabilidad y automatización
(66% en total) que en seguridad. Eso cambia el enfoque respecto a Security Specialty.

## Temas por dominio (verificados en la guía)

**Dominio 1: monitoreo y logging**
- Métricas, alarmas y filtros de logs con CloudWatch, CloudTrail y Amazon Managed Service for Prometheus.
- CloudWatch agent para EC2, ECS y EKS.
- Alarmas compuestas y alarmas que disparan servicios directamente o vía EventBridge.
- Notificaciones a SNS desde alarmas (el listado en japonés lo incluye; el inglés no).
- Dashboards compartidos entre cuentas y regiones.

**Dominio 4: seguridad y cumplimiento**
- IAM: políticas de contraseña, MFA, roles, federación, resource policies y condiciones.
- Auditoría de acceso con CloudTrail, IAM Access Analyzer y el simulador de políticas IAM.
- Cumplimiento continuo con AWS Config, incluyendo conformance packs.
- Cifrado en reposo con KMS.
- Remediación de hallazgos de Security Hub, GuardDuty, AWS Config e Inspector.

## Labs con Floci: estado por servicio

La lista de servicios soportados por Floci (versión actual) incluye CloudWatch, CloudTrail,
AWS Config, IAM Access Analyzer, KMS, SSM, CloudFormation, Security Hub, GuardDuty,
Inspector y Managed Prometheus. Esto contradice la nota de CCP, que marca CloudTrail,
GuardDuty, Inspector y Security Hub como no soportados. Esa nota es anterior. Antes de
construir cada lab, verificar con una llamada real.

## Bonos y costos

- **SAA-C03 aprobada al primer intento:** aplica el extra de USD 100 (Q770) del PDF de
  planificación, además del bono base de Q1,500. Cobrar ambos requiere confirmar la
  condición con Talento Humano.
- **CloudOps Engineer Associate:** bono de Q1,500 y extra de Q770 si se aprueba al primer
  intento. Examen USD 150 con el 50% de descuento de AWS.

## Pendiente por confirmar con Talento Humano

- Si el bono de Q1,500 se paga una vez o mensual, desde qué fecha y con qué descuentos.
- Si el bono aplica con el nombre nuevo (CloudOps) o aparece en la tabla como SysOps.
- Si la empresa paga o reembolsa el examen.
