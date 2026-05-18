#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Add TD flashcards and create servicios_conceptos.json."""
import sys, json
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

FC_JSON = r'C:\Users\javie\Escritorio\CCP Certification\AWS-CCP_-Study-Method-\flask-app\data\flashcards.json'

# ─── NEW TD FLASHCARDS ──────────────────────────────────────────────────────
TD_FLASHCARDS = [
    # REDES Y CONECTIVIDAD
    ("Loose Coupling", "Un cambio o falla en un componente NO debe propagarse a otros componentes.", "D3"),
    ("Internet Gateway", "Gateway que permite a instancias EC2 en subred PÚBLICA conectarse a Internet.", "D3"),
    ("NAT Gateway", "Gateway que permite a instancias EC2 en subred PRIVADA conectarse a Internet.", "D3"),
    ("AWS Direct Connect", "Conexión de red dedicada (fibra óptica 1 o 10 Gbps) entre tu data center on-premises y AWS. Ofrece baja latencia, alto rendimiento, sin ISP intermediario.", "D3"),
    ("Amazon Route 53", "Servicio DNS en la nube altamente disponible y escalable. Soporta routing por latencia, peso, failover y geolocalización.", "D3"),
    ("AWS Global Accelerator", "Red global AWS que mejora disponibilidad de apps usando una dirección IP estática anycast. No usa caché, usa proxy de paquetes.", "D3"),
    ("Amazon CloudFront", "CDN (Content Delivery Network): acelera entrega de contenido web estático y dinámico a usuarios finales desde edge locations. Protección DDoS integrada.", "D3"),
    ("Elastic Load Balancer (ELB)", "Distribuye tráfico entrante entre múltiples targets. Escala automáticamente y enruta solo a targets saludables. Es multi-AZ.", "D3"),
    ("Active-Passive Failover", "Configuración donde un recurso primario está activo y uno secundario está en standby, listo si el primario falla.", "D3"),
    ("AWS Storage Gateway", "Servicio que conecta tu dispositivo on-premises con almacenamiento cloud AWS. Solución híbrida para ampliar almacenamiento local a S3.", "D3"),

    # SEGURIDAD E IDENTIDAD
    ("AWS Firewall Manager", "Herramienta de gestión de seguridad para configurar reglas de AWS WAF en múltiples cuentas de forma centralizada.", "D2"),
    ("AWS Artifact", "Repositorio de documentos de cumplimiento como reportes SOC (Service Organization Controls) y acuerdos de AWS.", "D2"),
    ("IAM User", "Identidad IAM que usa access keys para gestionar recursos vía AWS CLI. Representa una persona dentro de la organización.", "D2"),
    ("IAM Role", "Rol que otorga acceso TEMPORAL a recursos AWS. Se puede asignar a usuarios, servicios o aplicaciones.", "D2"),
    ("IAM Group", "Gestiona permisos comunes para un gran número de usuarios IAM. Los usuarios heredan las políticas del grupo.", "D2"),
    ("Bucket Policy", "Política basada en recurso para otorgar permisos de acceso a tu bucket S3 y sus objetos.", "D2"),
    ("Amazon Cognito Identity Pools", "Provee credenciales AWS para dar a tus usuarios acceso a otros servicios AWS. Identidad para apps web y móviles.", "D2"),
    ("Amazon Macie", "Servicio que descubre, clasifica y protege datos sensibles como PII (información personal) o propiedad intelectual usando ML.", "D2"),
    ("Amazon GuardDuty", "Servicio de detección de amenazas que monitorea continuamente actividad maliciosa en tu cuenta AWS usando ML y anomaly detection.", "D2"),
    ("Multi-Factor Authentication (MFA)", "Método de autenticación adicional que previene acceso no autorizado aunque la contraseña sea comprometida.", "D2"),
    ("Security Group", "Firewall virtual STATEFUL (con estado) que controla el tráfico a nivel de instancia EC2. Solo reglas ALLOW.", "D2"),
    ("Amazon Inspector", "Servicio de evaluación de seguridad automatizada para mejorar seguridad y cumplimiento. Evalúa EC2, imágenes de contenedor y Lambda.", "D2"),
    ("AWS Shield", "Protección gestionada contra ataques DDoS. Standard: gratuito para todos. Advanced: protección premium de pago.", "D2"),
    ("AWS WAF", "Filtra tráfico web mediante reglas basadas en IPs, headers HTTP, body o URLs. Protege contra SQLi y XSS.", "D2"),
    ("AWS Key Management Service (KMS)", "Gestiona, crea y controla claves criptográficas para servicios AWS y aplicaciones. Cifrado automático en CloudTrail, S3 Glacier, Storage Gateway.", "D2"),
    ("AWS CloudHSM", "Servicio criptográfico para crear y mantener módulos de seguridad hardware (HSM) en AWS. Gestión completa de claves propias.", "D2"),
    ("Amazon Detective", "Simplifica la investigación de hallazgos de seguridad e identificación de causa raíz usando ML y grafos.", "D2"),
    ("Least-Privilege Permissions", "Principio de seguridad: otorgar a usuarios SOLO el acceso mínimo necesario para sus tareas requeridas.", "D2"),
    ("Attribute-based Access Control (ABAC)", "Estrategia de autorización que define permisos basados en atributos (tags) en vez de roles.", "D2"),
    ("IAM Policy Simulator", "Servicio AWS que permite evaluar y probar políticas IAM antes de aplicarlas en producción.", "D2"),

    # ALMACENAMIENTO
    ("Amazon S3 (Simple Storage Service)", "Almacenamiento de objetos: guarda datos como objetos dentro de buckets. Escala infinita, alta durabilidad (99.999999999%).", "D3"),
    ("S3 Lifecycle Policy", "Transfiere automáticamente datos poco accedidos en S3 a una clase de almacenamiento más económica según reglas configuradas.", "D3"),
    ("Amazon Glacier", "Almacenamiento de largo plazo (meses a décadas). 3 niveles de recuperación: expedited (minutos), standard (horas), bulk (varias horas).", "D3"),
    ("Amazon EFS (Elastic File System)", "Almacenamiento de archivos serverless y totalmente elástico. Multi-AZ, compartido entre múltiples instancias EC2 Linux.", "D3"),
    ("Amazon EBS (Elastic Block Store)", "Volúmenes de almacenamiento a nivel de bloque para instancias EC2. Vinculado a una sola AZ. Persiste tras detener la instancia.", "D3"),
    ("AWS Snowball", "Dispositivo físico para mover TBs o PBs de datos hacia/desde AWS de forma segura y offline.", "D3"),
    ("AWS Snowmobile", "Camión de datos: transfiere cientos de petabytes o exabytes hacia/desde AWS. Mejor que Snowball para >10PB.", "D3"),
    ("Multipart Upload", "Feature de S3 que permite subir un objeto grande en partes independientes, mejorando throughput y recuperación de errores.", "D3"),

    # CÓMPUTO Y ESCALADO
    ("AWS Auto Scaling", "Escala automáticamente la capacidad de recursos AWS según el tráfico entrante para mejorar disponibilidad y reducir costos.", "D3"),
    ("Predictive Scaling", "Capacidad de Auto Scaling que analiza patrones de tráfico pasados para predecir y programar ajustes futuros de EC2.", "D3"),
    ("Spot Instance", "Opción de compra que usa capacidad EC2 no utilizada con hasta 90% de descuento vs On-Demand. Puede ser interrumpida.", "D3"),
    ("Dedicated Host", "Servidor físico totalmente dedicado a tu uso. Permite usar licencias de software existentes ligadas a servidor físico.", "D3"),
    ("AWS Fargate", "Tecnología para correr contenedores ECS/EKS SIN gestionar servidores ni clusters EC2. Serverless para contenedores.", "D3"),
    ("Amazon ECS (Elastic Container Service)", "Servicio de gestión de contenedores: ejecuta, detiene y gestiona contenedores Docker en un cluster. Integra con ALB.", "D3"),
    ("Amazon EKS (Elastic Kubernetes Service)", "Servicio gestionado que simplifica deployment, gestión y escalado de clusters Kubernetes en AWS.", "D3"),
    ("Kubernetes", "Sistema open-source de orquestación de contenedores para desplegar y gestionar apps containerizadas a escala.", "D3"),
    ("AWS Elastic Beanstalk", "Servicio PaaS que simplifica el deployment y gestión de aplicaciones en AWS. Auto-gestiona EC2, ALB, ASG. Gratis, pagas la infra.", "D3"),
    ("AWS Batch", "Ejecuta grandes volúmenes de trabajos de batch computing en AWS de forma rápida y eficiente en EC2/Spot.", "D3"),
    ("Amazon Lightsail", "Servicio AWS simplificado para lanzar y gestionar VPS fácilmente. Ideal para principiantes. Sin auto-scaling avanzado.", "D3"),
    ("Batch Computing", "Serie de programas (jobs) que se ejecutan en computadoras sin intervención manual. AWS Batch lo gestiona automáticamente.", "D3"),

    # BASES DE DATOS
    ("Amazon DynamoDB", "Base de datos NoSQL serverless, fully managed, para datos clave-valor. Millones de peticiones/seg, latencia de milisegundos.", "D3"),
    ("DynamoDB Standard-IA", "Clase de tabla DynamoDB que reduce costos para tablas con datos poco accedidos (Infrequent Access).", "D3"),
    ("Amazon RDS (Relational Database Service)", "BD relacional gestionada por AWS. Soporta MySQL, PostgreSQL, MariaDB, Oracle, SQL Server, Aurora. Auto-parches y backups.", "D3"),
    ("Amazon Aurora", "Motor de BD relacional fully managed, compatible con MySQL y PostgreSQL. 5x más rápido que MySQL estándar. Auto-escala.", "D3"),
    ("Aurora Replica", "Conectada al mismo volumen de almacenamiento que la instancia DB primaria. Solo soporta operaciones de lectura. Hasta 15 réplicas.", "D3"),
    ("Amazon Redshift", "Data warehouse serverless para OLAP (analítica). Almacenamiento en columnas, consultas en paralelo masivo. Escala a PBs.", "D3"),
    ("Amazon ElastiCache", "Caché en memoria distribuida: Redis o Memcached gestionado. Alta performance, baja latencia. Reduce carga en BD.", "D3"),
    ("AWS DMS (Database Migration Service)", "Migración y replicación de BD a AWS con mínimo downtime. Soporta migraciones homogéneas y heterogéneas.", "D3"),
    ("RDS Storage Auto Scaling", "Escala automáticamente la capacidad de almacenamiento de RDS en respuesta a workloads crecientes, sin downtime.", "D3"),

    # MONITOREO Y GESTIÓN
    ("Amazon CloudWatch", "Métricas, dashboards y alarmas para todos los servicios AWS. Puede enviar notificaciones SNS al superar umbrales.", "D3"),
    ("AWS CloudTrail", "Monitorea y registra continuamente actividades de la cuenta: acciones de usuario desde consola, SDK y CLI. Auditoría.", "D3"),
    ("AWS Config", "Audita y registra configuraciones y cambios de recursos AWS a lo largo del tiempo. Evalúa cumplimiento con políticas.", "D2"),
    ("Amazon EventBridge", "Bus de eventos que extiende CloudWatch Events conectando apps y SaaS de terceros. Permite workflows automatizados.", "D3"),
    ("AWS Health Dashboard", "Vista centralizada de disponibilidad y operaciones de recursos AWS. Estado general de servicios y alertas personalizadas.", "D3"),
    ("AWS X-Ray", "Rastreo distribuido: analiza comportamiento de microservicios, identifica cuellos de botella, errores y latencias.", "D3"),
    ("Instance Metadata", "Datos asociados con una instancia EC2 accesibles en http://169.254.169.254/latest/meta-data. Útil para configuración de apps.", "D3"),

    # COSTOS Y FACTURACIÓN
    ("AWS Cost Explorer", "Visualiza y analiza costos y uso AWS. Pronostica gastos futuros basándose en consumo pasado (hasta 12 meses).", "D4"),
    ("Cost Allocation Tags", "Categoriza y rastrea costos AWS a nivel detallado. Útil para asignar costos por proyecto, equipo o entorno.", "D4"),
    ("All Upfront Reserved Instance", "Opción más económica al comprar una Reserved Instance: pago total por adelantado por 1 o 3 años.", "D4"),
    ("Convertible Reserved Instance", "Tipo de RI que permite cambiar familia, tipo, plataforma, scope o tenancy. Más flexible pero menor descuento.", "D4"),
    ("AWS Budgets", "Establece presupuestos y recibe alertas cuando los costos superan el umbral definido. 2 presupuestos gratis.", "D4"),
    ("AWS Pricing Calculator", "Herramienta de estimación: calcula el costo de usar servicios AWS según tus parámetros de uso específicos.", "D4"),
    ("AWS TCO Calculator", "Herramienta que ayuda a estimar los gastos totales de propiedad (TCO) al operar aplicaciones en AWS vs on-premises.", "D4"),
    ("AWS Cost and Usage Reports (CUR)", "Provee información más detallada sobre uso de recursos AWS y cargos. Datos a S3 en CSV para análisis en Redshift/Athena.", "D4"),
    ("Consolidated Billing", "Feature de AWS Organizations: combina pago de múltiples cuentas en un solo método. Comparte descuentos por volumen.", "D4"),
    ("AWS Cost Anomaly Detection", "Monitorea costos continuamente con ML para detectar gastos inusuales y alertar automáticamente.", "D4"),

    # INFRAESTRUCTURA GLOBAL Y MIGRACIÓN
    ("AWS Regions", "Ubicación geográfica con mínimo 3 AZs. Para elegirla: cumplimiento legal, proximidad, servicios disponibles, precios.", "D1"),
    ("Availability Zones", "Uno o más data centers discretos con energía, red y conectividad redundantes en una misma región. Mínimo 3 por región.", "D1"),
    ("Go Global in Minutes", "Ventaja del cloud: desplegar aplicaciones en múltiples regiones mundiales con solo unos pocos clicks.", "D1"),
    ("AWS Organizations", "Gestión de múltiples cuentas AWS en una organización centralizada. Facturación unificada, SCPs, OUs.", "D1"),
    ("AWS Marketplace", "Plataforma digital con miles de listados de software de terceros: AMIs, SaaS, CloudFormation templates, contenedores.", "D4"),
    ("Amazon Machine Images (AMIs)", "Personalización de instancia EC2 con SO, software y configuración. Vinculada a una región. Copiable entre regiones.", "D3"),
    ("AWS Snowball (edge)", "Dispositivos físicos durables para usar cómputo y almacenamiento AWS en entornos edge y transferir datos offline.", "D3"),
    ("AWS CodeCommit", "Servicio de control de fuente para hospedar repositorios Git privados en AWS. Alternativa a GitHub.", "D3"),

    # SOPORTE Y ARQUITECTURA
    ("Technical Account Manager (TAM)", "Punto de contacto técnico designado para clientes Enterprise: mantiene un entorno AWS operacionalmente saludable.", "D4"),
    ("AWS Trusted Advisor", "Inspecciona tu entorno AWS y hace recomendaciones en 5 categorías: costos, rendimiento, seguridad, tolerancia a fallos, límites.", "D4"),
    ("Developer Support Plan", "Plan de soporte más bajo con casos técnicos ilimitados. Acceso por email en horario laboral. Para desarrollo/testing.", "D4"),
    ("Operational Excellence (WAF Pillar)", "Pilar WAF: ejecutar y supervisar sistemas, mejora continua de procesos. Usa CloudFormation, Config, CloudWatch, X-Ray.", "D1"),
    ("Decouple Your Components", "Mejor práctica cloud: usar SOA (Service-Oriented Architecture). Los componentes no deben depender directamente unos de otros.", "D1"),
    ("People Perspective (CAF)", "Perspectiva del AWS CAF: alinea tecnología y negocio para evolucionar hacia cultura de crecimiento continuo y aprendizaje.", "D1"),

    # IA / ML Y ANALYTICS
    ("Amazon Rekognition", "Servicio de ML para análisis de imágenes y videos: detecta objetos, personas, texto y contenido explícito.", "D3"),
    ("Amazon Athena", "Servicio de consultas interactivo serverless para analizar datos directamente en S3 usando SQL estándar. $5/TB analizado.", "D3"),
    ("Amazon QuickSight", "Herramienta de business analytics cloud: crea visualizaciones, análisis ad-hoc e insights de negocio en cualquier dispositivo.", "D3"),
    ("AWS CodeBuild", "Compila código fuente, ejecuta pruebas y produce paquetes de software listos para desplegar. Serverless, sin servidor de build.", "D3"),

    # OTROS SERVICIOS CLAVE
    ("Amazon SNS (Simple Notification Service)", "Servicio pub/sub: envía mensajes a múltiples suscriptores simultáneamente. Desacopla aplicaciones. Fan-out.", "D3"),
    ("Amazon SQS (Simple Queue Service)", "Cola de mensajes fully managed para desacoplar componentes. Retención de 4 días (máx 14). Elimina mensajes tras leerlos.", "D3"),
    ("Amazon CloudFormation", "Define y despliega recursos AWS usando infraestructura-como-código (IaC) en JSON o YAML. Crea stacks completos.", "D3"),
    ("Amazon WorkSpaces", "VDI gestionado: escritorios Windows/Linux virtuales en la nube. Elimina gestión de OS, patches e infraestructura VDI.", "D3"),
    ("Amazon Connect", "Contact center cloud que permite atención al cliente a menor costo. Integra con CRM y servicios AWS.", "D3"),
]

# ─── LOAD EXISTING FLASHCARDS ────────────────────────────────────────────────
with open(FC_JSON, encoding='utf-8') as f:
    existing = json.load(f)

max_id = max(fc['id'] for fc in existing)
existing_terms = {fc['q'].lower().strip() for fc in existing}

# ─── DEDUPLICATE AND BUILD NEW FLASHCARDS ────────────────────────────────────
new_fcs = []
dupes = 0
for term, definition, domain in TD_FLASHCARDS:
    key = term.lower().strip()
    if key in existing_terms:
        dupes += 1
        continue
    max_id += 1
    new_fcs.append({
        "id": max_id,
        "d": domain,
        "q": term,
        "a": definition
    })
    existing_terms.add(key)

print(f'New unique flashcards: {len(new_fcs)} (duplicates skipped: {dupes})')
print(f'Total will be: {len(existing) + len(new_fcs)}')

# ─── SAVE ────────────────────────────────────────────────────────────────────
merged = existing + new_fcs
with open(FC_JSON, 'w', encoding='utf-8') as f:
    json.dump(merged, f, ensure_ascii=False, indent=2)

print(f'Saved {len(merged)} flashcards to flashcards.json')
for fc in new_fcs[:5]:
    print(f'  Q{fc["id"]}: {fc["q"]} → {fc["a"][:60]}...')
