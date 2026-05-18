#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Create servicios_conceptos.json from Udemy CCP notes."""
import sys, json
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

CONCEPTOS_JSON = r'C:\Users\javie\Escritorio\CCP Certification\AWS-CCP_-Study-Method-\flask-app\data\servicios_conceptos.json'

CONCEPTOS = [
  # ──── DOMINIO 1: CLOUD CONCEPTS ──────────────────────────────────────────
  {
    "id": 1, "d": "D1", "categoria": "Cloud Computing",
    "servicio": "Cloud Computing",
    "que_es": "Suministro bajo demanda de potencia de cálculo, almacenamiento y otros recursos informáticos a través de Internet con pago por uso.",
    "cuando_usar": "Cuando necesites flexibilidad, escalabilidad y reducir la inversión inicial en infraestructura.",
    "ventajas": [
      "Cambia CAPEX por OPEX (reduce TCO)",
      "Economías de escala masivas",
      "Deja de adivinar la capacidad",
      "Mayor velocidad y agilidad",
      "Global en minutos"
    ],
    "tipos": ["IaaS: EC2 (control total)", "PaaS: Elastic Beanstalk (solo el código)", "SaaS: Rekognition (listo para usar)"],
    "no_confundir": ""
  },
  {
    "id": 2, "d": "D1", "categoria": "Infraestructura Global",
    "servicio": "Regiones, AZs y Edge Locations",
    "que_es": "Regiones = áreas geográficas (mín 3 AZs). AZs = data centers aislados con red redundante. Edge Locations = puntos CloudFront/Route 53.",
    "cuando_usar": "Elegir región por: 1) Cumplimiento legal, 2) Proximidad, 3) Servicios disponibles, 4) Precios.",
    "ventajas": ["Alta disponibilidad multi-AZ", "Baja latencia global con edge locations", "Recuperación de desastres"],
    "tipos": [],
    "no_confundir": "Edge Locations ≠ AZs. Edge locations son para CloudFront (CDN), no para EC2."
  },
  {
    "id": 3, "d": "D1", "categoria": "Arquitectura",
    "servicio": "Well-Architected Framework (6 pilares)",
    "que_es": "Marco de referencia de AWS con 6 pilares para construir infraestructura segura, eficiente y resiliente.",
    "cuando_usar": "Revisar o diseñar cualquier arquitectura en AWS. Mnemónico: ESFE-OS",
    "ventajas": [
      "E: Excelencia Operativa (procesos, mejora continua)",
      "S: Seguridad (IAM, cifrado, trazabilidad)",
      "F: Fiabilidad/Fault Tolerance (recuperación, escalado horizontal)",
      "E: Eficiencia del Rendimiento (recursos correctos para la demanda)",
      "O: Optimización de Costos (paga por lo que usas)",
      "S: Sostenibilidad (minimizar impacto ambiental)"
    ],
    "tipos": [],
    "no_confundir": "Well-Architected Tool (WA Tool) = herramienta para revisar arquitecturas contra los 6 pilares."
  },
  {
    "id": 4, "d": "D1", "categoria": "Migración",
    "servicio": "AWS Cloud Adoption Framework (CAF)",
    "que_es": "Marco para construir y ejecutar un plan de transformación digital con AWS. 6 perspectivas: 3 empresariales + 3 técnicas.",
    "cuando_usar": "Planificar la adopción de cloud a nivel organizacional.",
    "ventajas": [
      "Empresa: ROI y casos de negocio",
      "Personas: Cultura y cambio organizacional",
      "Gobierno: Riesgos y cumplimiento",
      "Plataforma: Arquitectura técnica",
      "Seguridad: Confidencialidad e integridad",
      "Operaciones: Continuidad del servicio"
    ],
    "tipos": [],
    "no_confundir": "CAF ≠ Well-Architected. CAF = adopción cloud a nivel org. WAF = arquitectura técnica."
  },
  {
    "id": 5, "d": "D1", "categoria": "Modelo de Responsabilidad",
    "servicio": "Shared Responsibility Model",
    "que_es": "AWS es responsable de la seguridad DE la nube. El cliente es responsable de la seguridad EN la nube.",
    "cuando_usar": "Siempre que se tome una decisión sobre quién gestiona qué.",
    "ventajas": [
      "AWS: Hardware, red, AZs, hipervisor, servicios gestionados",
      "Cliente: SO invitado, parches, configuración de red, IAM, datos",
      "Compartido: Parches (según servicio), config, formación"
    ],
    "tipos": [],
    "no_confundir": "En servicios gestionados (RDS, Lambda) AWS hace más (SO, parches). En EC2, el cliente hace más."
  },

  # ──── DOMINIO 2: SECURITY & COMPLIANCE ───────────────────────────────────
  {
    "id": 10, "d": "D2", "categoria": "Identidad y Acceso",
    "servicio": "AWS IAM",
    "que_es": "Identity and Access Management: gestiona usuarios, grupos, roles y políticas para controlar el acceso a AWS.",
    "cuando_usar": "Siempre que necesites controlar quién puede hacer qué en AWS.",
    "ventajas": [
      "Usuarios = personas (access keys para CLI/SDK)",
      "Grupos = conjuntos de usuarios con permisos comunes",
      "Roles = permisos temporales (para servicios o cross-account)",
      "Políticas = documentos JSON con permisos",
      "Principio de mínimo privilegio"
    ],
    "tipos": ["IAM Policy Simulator: prueba políticas antes de aplicar", "IAM Credentials Report: auditoría de credenciales", "IAM Access Advisor: últimos accesos por servicio"],
    "no_confundir": "IAM es global. Cuenta root: solo para configuración inicial. MFA es obligatorio para cuentas con privilegios."
  },
  {
    "id": 11, "d": "D2", "categoria": "Protección DDoS",
    "servicio": "AWS Shield",
    "que_es": "Protección gestionada contra ataques DDoS. Standard gratis para todos, Advanced de pago con protección avanzada.",
    "cuando_usar": "Standard: siempre activo. Advanced: apps críticas que necesitan protección DDoS avanzada 24/7.",
    "ventajas": ["Standard: protege capa 3/4 gratis", "Advanced: protección sofisticada + soporte 24/7 + protección de costos"],
    "tipos": [],
    "no_confundir": "WAF filtra tráfico (capa 7). Shield protege contra DDoS (capa 3/4). CloudFront+Shield = doble protección."
  },
  {
    "id": 12, "d": "D2", "categoria": "Firewall Aplicación",
    "servicio": "AWS WAF (Web Application Firewall)",
    "que_es": "Filtra solicitudes web basadas en reglas: IPs, headers, body, URLs. Protege contra SQL injection y XSS.",
    "cuando_usar": "Proteger apps web en ALB, API Gateway o CloudFront contra ataques comunes OWASP.",
    "ventajas": ["Reglas basadas en IP, geolocalización, tasa de requests", "Bloquea SQLi, XSS", "Integra con CloudFront, ALB, API Gateway"],
    "tipos": [],
    "no_confundir": "WAF = capa 7 (HTTP). Shield = capa 3/4 (DDoS). NACL = capa de subred. Security Group = capa instancia."
  },
  {
    "id": 13, "d": "D2", "categoria": "Detección de Amenazas",
    "servicio": "Amazon GuardDuty",
    "que_es": "Detección inteligente de amenazas usando ML, analiza CloudTrail, VPC Flow Logs y DNS logs.",
    "cuando_usar": "Detectar actividad maliciosa: cuentas comprometidas, reconocimiento, ataques de criptomonedas.",
    "ventajas": ["No requiere agentes", "ML para anomaly detection", "Se conecta a Network Firewall para bloquear"],
    "tipos": [],
    "no_confundir": "GuardDuty = REACTIVO (detecta amenazas activas). Inspector = PROACTIVO (encuentra vulnerabilidades antes de ser explotadas)."
  },
  {
    "id": 14, "d": "D2", "categoria": "Vulnerabilidades",
    "servicio": "Amazon Inspector",
    "que_es": "Evaluación de seguridad automatizada: escanea EC2 (vía SSM agent), imágenes de contenedor y funciones Lambda.",
    "cuando_usar": "Identificar vulnerabilidades de software y exposición de red antes de ser explotadas.",
    "ventajas": ["Integra con SSM Agent en EC2", "Escanea CVEs en imágenes de contenedor", "Asocia puntuaciones de riesgo"],
    "tipos": [],
    "no_confundir": "Inspector = vulnerabilidades en tu código/OS. GuardDuty = amenazas activas. Macie = datos sensibles."
  },
  {
    "id": 15, "d": "D2", "categoria": "Datos Sensibles",
    "servicio": "Amazon Macie",
    "que_es": "Servicio de seguridad usando ML para descubrir y proteger datos sensibles (PII) en S3.",
    "cuando_usar": "Cumplimiento de privacidad: detectar SSNs, tarjetas de crédito, pasaportes en buckets S3.",
    "ventajas": ["Detección automática de PII", "Alertas al encontrar datos sensibles", "Dashboard de visibilidad"],
    "tipos": [],
    "no_confundir": "Macie = datos sensibles en S3. GuardDuty = amenazas de seguridad. Inspector = vulnerabilidades."
  },
  {
    "id": 16, "d": "D2", "categoria": "Auditoría",
    "servicio": "AWS Config",
    "que_es": "Audita y registra configuraciones y cambios de recursos AWS a lo largo del tiempo. Evalúa cumplimiento.",
    "cuando_usar": "Verificar si SSH está abierto sin restricción, si buckets son públicos, rastrear cambios de configuración.",
    "ventajas": ["Historial de configuraciones", "Alertas SNS por cambios", "Rules para compliance automático"],
    "tipos": [],
    "no_confundir": "Config = qué cambió (configuración). CloudTrail = quién lo cambió (acciones/API calls)."
  },
  {
    "id": 17, "d": "D2", "categoria": "Cifrado",
    "servicio": "AWS KMS (Key Management Service)",
    "que_es": "Gestiona claves criptográficas para cifrar datos en reposo y en tránsito en servicios AWS.",
    "cuando_usar": "Cifrar S3, EBS, RDS, CloudTrail, cualquier dato sensible almacenado en AWS.",
    "ventajas": ["Integración nativa con todos los servicios AWS", "Rotación automática de claves", "Auditoría con CloudTrail"],
    "tipos": ["CMK del cliente: tú creas y gestionas", "CMK de AWS: AWS gestiona por ti", "CloudHSM: hardware físico dedicado"],
    "no_confundir": "KMS = claves gestionadas en software. CloudHSM = módulo de hardware dedicado para máximo control."
  },
  {
    "id": 18, "d": "D2", "categoria": "Secretos",
    "servicio": "AWS Secrets Manager",
    "que_es": "Almacena y rota automáticamente secretos (credenciales DB, API keys). Integra con RDS, Redshift.",
    "cuando_usar": "Guardar credenciales de BD que deben rotarse automáticamente sin downtime.",
    "ventajas": ["Rotación automática con Lambda", "Integración nativa con RDS", "Auditoría con CloudTrail"],
    "tipos": [],
    "no_confundir": "Secrets Manager = rotación automática. SSM Parameter Store = configuración general (más económico, sin rotación automática)."
  },

  # ──── DOMINIO 3: CLOUD TECHNOLOGY & SERVICES ─────────────────────────────
  {
    "id": 20, "d": "D3", "categoria": "Cómputo",
    "servicio": "Amazon EC2",
    "que_es": "Máquinas virtuales (IaaS) en la nube. Alquila CPU, RAM, red y almacenamiento. Control total del SO.",
    "cuando_usar": "Apps que necesitan control total del SO, cargas de trabajo estables, lifting-and-shift.",
    "ventajas": ["Múltiples tipos: General, Compute, Memory, Storage optimizado", "Security Groups como firewall", "Bootstrapping con User Data"],
    "tipos": [
      "On-Demand: pago por segundo, sin compromiso",
      "Reserved (1-3 años): hasta 72% descuento, cargas estables",
      "Spot: hasta 90% descuento, puede interrumpirse",
      "Dedicated Host: licencias por servidor",
      "Savings Plans: compromiso de $ por hora"
    ],
    "no_confundir": "EC2 = IaaS (gestionas el SO). Beanstalk = PaaS (solo el código). Lambda = Serverless (solo la función)."
  },
  {
    "id": 21, "d": "D3", "categoria": "Cómputo Serverless",
    "servicio": "AWS Lambda",
    "que_es": "Funciones serverless: ejecuta código sin aprovisionar servidores. Pago por invocación y duración.",
    "cuando_usar": "Eventos discretos, backends de API, procesamiento de archivos, triggers de S3/DynamoDB.",
    "ventajas": ["Sin servidor que gestionar", "Escala automáticamente", "Capa gratuita: 1M requests/mes", "Dirigido por eventos"],
    "tipos": [],
    "no_confundir": "Lambda: máx 15 min, límite de memoria. Batch: sin límite de tiempo, usa EC2/Spot. Para imágenes de contenedor: ECS/Fargate."
  },
  {
    "id": 22, "d": "D3", "categoria": "Almacenamiento",
    "servicio": "Amazon S3",
    "que_es": "Almacenamiento de objetos ilimitado. Durabilidad 99.999999999%. Objetos hasta 5TB en buckets con nombre único global.",
    "cuando_usar": "Backups, data lakes, hosting web estático, almacenamiento de logs, archivos multimedia.",
    "ventajas": ["Clases de almacenamiento para optimizar costo", "Versionado, replicación cross-region", "Lifecycle policies para mover datos"],
    "tipos": [
      "Standard: acceso frecuente, baja latencia",
      "Standard-IA: acceso poco frecuente, mín 30 días",
      "One Zone-IA: una sola AZ, más barato",
      "Glacier Instant Retrieval: archivos trimestrales, recupera en ms, mín 90 días",
      "Glacier Flexible Retrieval: recupera en 1-5min/3-5h/5-12h, mín 90 días",
      "Glacier Deep Archive: más barato, recupera en 12h/48h, mín 180 días",
      "Intelligent-Tiering: mueve automáticamente según uso"
    ],
    "no_confundir": "S3 = objetos. EBS = bloques (para EC2, una sola AZ). EFS = archivos (multi-AZ, Linux). FSx = Windows/Lustre."
  },
  {
    "id": 23, "d": "D3", "categoria": "Red",
    "servicio": "Amazon VPC",
    "que_es": "Red privada virtual para desplegar recursos AWS. Define subredes públicas/privadas, tablas de ruta, gateways.",
    "cuando_usar": "Siempre: todos los recursos EC2, RDS, etc. se lanzan en una VPC.",
    "ventajas": ["Subredes públicas (Internet Gateway) y privadas (NAT Gateway)", "Security Groups (stateful, instancia) + NACLs (stateless, subred)", "VPC Peering para conectar VPCs"],
    "tipos": [
      "Security Group: stateful, solo ALLOW, nivel instancia",
      "NACL: stateless, ALLOW y DENY, nivel subred",
      "VPC Endpoint Gateway: S3 y DynamoDB (sin Internet)",
      "VPC Endpoint Interface: otros servicios (PrivateLink)"
    ],
    "no_confundir": "Security Group = stateful (retorno automático). NACL = stateless (necesitas reglas de retorno explícitas)."
  },
  {
    "id": 24, "d": "D3", "categoria": "Red Híbrida",
    "servicio": "Conectividad Híbrida (VPN vs Direct Connect)",
    "que_es": "Site-to-Site VPN: conexión encriptada por Internet pública. Direct Connect: fibra dedicada, sin Internet.",
    "cuando_usar": "VPN: conexión rápida de establecer (días). Direct Connect: alta velocidad, baja latencia, privada (semanas/meses).",
    "ventajas": ["VPN: económico, encriptado, rápido de establecer", "Direct Connect: hasta 10 Gbps, baja latencia, sin Internet"],
    "tipos": [],
    "no_confundir": "VPN pasa por Internet pública (encriptado). Direct Connect = fibra dedicada (no toca Internet). Ambos se complementan con Transit Gateway."
  },
  {
    "id": 25, "d": "D3", "categoria": "Escalado",
    "servicio": "Auto Scaling + ELB",
    "que_es": "Auto Scaling Group (ASG): escala EC2 automáticamente. Elastic Load Balancer (ELB): distribuye tráfico entre instancias.",
    "cuando_usar": "Apps web con tráfico variable. Siempre juntos para alta disponibilidad.",
    "ventajas": ["ELB: ALB (HTTP/HTTPS, capa 7), NLB (TCP/UDP, capa 4, millones req), GLB (capa 3, firewalls)", "ASG: escalado dinámico, programado o predictivo", "Multi-AZ para alta disponibilidad"],
    "tipos": [],
    "no_confundir": "ELB distribuye tráfico. ASG escala instancias. Ambos trabajan juntos. CloudFront = CDN (caché), no balanceo de carga."
  },
  {
    "id": 26, "d": "D3", "categoria": "Bases de Datos",
    "servicio": "Elegir la BD correcta",
    "que_es": "RDS/Aurora: relacional SQL (OLTP). DynamoDB: NoSQL key-value. Redshift: analytics OLAP. ElastiCache: caché en memoria.",
    "cuando_usar": "RDS: apps transaccionales (e-commerce). DynamoDB: millones req/seg, esquema flexible. Redshift: BI y análisis. ElastiCache: reducir latencia de lectura.",
    "ventajas": [],
    "tipos": [
      "RDS/Aurora: SQL, multi-AZ, read replicas, backups automáticos",
      "DynamoDB: NoSQL, serverless, DAX para microsegundos",
      "Redshift: data warehouse columnar, OLAP",
      "ElastiCache: Redis/Memcached, caché en memoria",
      "DocumentDB: MongoDB compatible",
      "Neptune: grafos (redes sociales)",
      "QLDB: libro mayor inmutable (finanzas)",
      "Managed Blockchain: blockchain descentralizado"
    ],
    "no_confundir": "RDS = OLTP (transacciones). Redshift = OLAP (análisis). EMR = Hadoop BigData. Athena = SQL sobre S3."
  },
  {
    "id": 27, "d": "D3", "categoria": "Contenedores",
    "servicio": "ECS, EKS, Fargate, ECR",
    "que_es": "ECS: orquestación de contenedores Docker (tú gestionas EC2). Fargate: serverless para ECS/EKS. ECR: registry de imágenes Docker. EKS: Kubernetes gestionado.",
    "cuando_usar": "ECS: contenedores simples con EC2 subyacente. Fargate: sin gestionar servidores. EKS: si ya usas Kubernetes.",
    "ventajas": ["ECR: almacena y despliega imágenes Docker", "Fargate: paga por vCPU y memoria usada", "EKS: compatible con Kubernetes open-source"],
    "tipos": [],
    "no_confundir": "ECS ≠ EKS. ECS = orquestación nativa AWS. EKS = Kubernetes. Fargate funciona con ambos sin servidores."
  },
  {
    "id": 28, "d": "D3", "categoria": "Mensajería",
    "servicio": "SQS vs SNS vs Kinesis",
    "que_es": "SQS: cola de mensajes (pull, un consumidor). SNS: pub/sub (push, múltiples suscriptores). Kinesis: streaming en tiempo real.",
    "cuando_usar": "SQS: desacoplar componentes, procesamiento asíncrono. SNS: notificar múltiples sistemas. Kinesis: BigData en tiempo real.",
    "ventajas": ["SQS: retención 4-14 días, FIFO disponible", "SNS: fan-out a múltiples endpoints", "Kinesis: datos de streaming analítica en tiempo real"],
    "tipos": [],
    "no_confundir": "SQS = 1 consumidor (pull). SNS = múltiples suscriptores (push). Amazon MQ = protocolos abiertos (MQTT, AMQP) para migrar desde RabbitMQ/ActiveMQ."
  },
  {
    "id": 29, "d": "D3", "categoria": "Infraestructura como Código",
    "servicio": "CloudFormation vs CDK vs Beanstalk",
    "que_es": "CloudFormation: IaC con JSON/YAML. CDK: IaC con código (Python, JS, Java). Beanstalk: PaaS para apps (no IaC).",
    "cuando_usar": "CloudFormation: replicar infraestructura completa. CDK: devs que prefieren código. Beanstalk: deploy rápido sin gestionar infra.",
    "ventajas": ["CloudFormation: declarativo, cualquier recurso AWS", "CDK: compile a CloudFormation, más productivo", "Beanstalk: gratis, pagas instancias subyacentes"],
    "tipos": [],
    "no_confundir": "CloudFormation ≠ Beanstalk. CloudFormation = infra genérica. Beanstalk = apps web específicamente. CDK genera CloudFormation."
  },
  {
    "id": 30, "d": "D3", "categoria": "Monitoreo",
    "servicio": "CloudWatch vs CloudTrail vs Config",
    "que_es": "CloudWatch: métricas, logs y alarmas de servicios. CloudTrail: registro de API calls (quién hizo qué). Config: historial de configuraciones (qué cambió).",
    "cuando_usar": "CloudWatch: monitoreo operativo. CloudTrail: auditoría de seguridad. Config: compliance y cambios de config.",
    "ventajas": ["CloudWatch Logs: logs de Lambda, EC2, RDS, etc.", "CloudTrail: por defecto todas las regiones", "Config: historial de hasta 7 años"],
    "tipos": [],
    "no_confundir": "CloudWatch = performance/operaciones. CloudTrail = seguridad/auditoría (quién, cuándo, qué). Config = cumplimiento (cómo está configurado)."
  },
  {
    "id": 31, "d": "D3", "categoria": "Migración",
    "servicio": "Familia AWS Snow",
    "que_es": "Dispositivos físicos para migrar grandes volúmenes de datos sin Internet: Snowcone (8-14TB), Snowball Edge (80TB), Snowmobile (exabytes).",
    "cuando_usar": "Snowball: migrar TBs/PBs cuando la transferencia por Internet tardaría semanas. Snowmobile: >10PB.",
    "ventajas": ["Offline: no usa ancho de banda de Internet", "Snowball Edge: compute optimizado o storage optimizado", "OpsHub: aplicación para gestionar dispositivos Snow"],
    "tipos": [],
    "no_confundir": "DataSync: migración online (por Internet). Snow: migración offline (dispositivo físico). Storage Gateway: integración híbrida continua."
  },
  {
    "id": 32, "d": "D3", "categoria": "Global",
    "servicio": "CloudFront vs Global Accelerator vs S3 Transfer Acceleration",
    "que_es": "CloudFront: CDN con caché en edge locations. Global Accelerator: enruta a través de red AWS (sin caché). S3 Transfer Acceleration: sube a S3 vía edge.",
    "cuando_usar": "CloudFront: contenido estático o dinámico (videos, imágenes). Global Accelerator: apps de baja latencia global. S3 Transfer Acceleration: subir archivos grandes a S3.",
    "ventajas": [],
    "tipos": [],
    "no_confundir": "CloudFront usa caché (estático). Global Accelerator no usa caché (proxy de paquetes, TCP/UDP). Ambos usan edge locations."
  },

  # ──── DOMINIO 4: BILLING & SUPPORT ───────────────────────────────────────
  {
    "id": 40, "d": "D4", "categoria": "Facturación",
    "servicio": "Modelos de Precios AWS",
    "que_es": "4 principios: paga por lo que usas, ahorra cuando reserves, paga menos usando más, paga menos al crecer AWS.",
    "cuando_usar": "Siempre considerar el modelo más adecuado según el tipo de workload.",
    "ventajas": [
      "On-Demand: máxima flexibilidad, mayor costo",
      "Reserved (1-3 años): hasta 72% descuento para cargas estables",
      "Savings Plans: hasta 66% descuento, más flexible que RIs",
      "Spot: hasta 90% descuento, puede interrumpirse",
      "Dedicated Host: licencias existentes"
    ],
    "tipos": [],
    "no_confundir": "Standard RI = mejor descuento, no modificable. Convertible RI = puedes cambiar, menor descuento. Savings Plans = más flexible que ambos."
  },
  {
    "id": 41, "d": "D4", "categoria": "Herramientas de Costo",
    "servicio": "AWS Cost Management Tools",
    "que_es": "Conjunto de herramientas para gestionar y optimizar costos: Cost Explorer, Budgets, Trusted Advisor, CUR, Cost Anomaly Detection.",
    "cuando_usar": "Cost Explorer: analizar y predecir. Budgets: alertas de gasto. Trusted Advisor: recomendaciones. CUR: datos detallados para análisis.",
    "ventajas": [
      "Cost Explorer: previsión hasta 12 meses, top 5 servicios más costosos",
      "Budgets: alertas SNS, 2 presupuestos gratis",
      "Trusted Advisor: 7 checks gratis (Basic/Developer), full con Business/Enterprise",
      "CUR: datos más detallados, a S3, análisis con Athena/Redshift",
      "Cost Anomaly Detection: ML para detectar gastos inusuales"
    ],
    "tipos": [],
    "no_confundir": "Cost Explorer = análisis histórico + predicción. Budgets = alertas de umbral. CUR = datos brutos detallados."
  },
  {
    "id": 42, "d": "D4", "categoria": "Soporte",
    "servicio": "Planes de Soporte AWS",
    "que_es": "5 niveles de soporte: Basic, Developer, Business, Enterprise On-Ramp, Enterprise.",
    "cuando_usar": "Elegir según criticidad de la carga de trabajo y presupuesto.",
    "ventajas": [
      "Basic: gratis, 7 checks Trusted Advisor, Health Dashboard",
      "Developer: email horario laboral, 1 contacto, para dev/test",
      "Business: 24/7 teléfono, full Trusted Advisor, <4h urgente/<1h crítico",
      "Enterprise On-Ramp: grupo de TAMs, <30min crítico",
      "Enterprise: TAM designado, <15min crítico, Concierge Support Team"
    ],
    "tipos": [],
    "no_confundir": "Concierge Support Team = solo Enterprise. TAM = Enterprise On-Ramp (grupo) y Enterprise (designado). Business: primero con soporte telefónico 24/7."
  },
  {
    "id": 43, "d": "D4", "categoria": "Organizaciones",
    "servicio": "AWS Organizations",
    "que_es": "Gestión centralizada de múltiples cuentas AWS. Facturación unificada, SCPs (Service Control Policies), OUs.",
    "cuando_usar": "Empresas con múltiples equipos o proyectos que necesitan cuentas separadas pero gestión centralizada.",
    "ventajas": [
      "Facturación consolidada: descuentos por volumen compartidos",
      "SCPs: restringen qué puede hacer cada cuenta (no aplica a master)",
      "OUs: organizar cuentas (ej: Dev, Prod, Seguridad)",
      "Control Tower: automatiza setup de multi-cuentas con best practices"
    ],
    "tipos": [],
    "no_confundir": "SCP ≠ IAM Policy. SCP establece límites máximos de permisos por cuenta/OU. IAM dentro de la cuenta gestiona usuarios específicos."
  }
]

# Save
with open(CONCEPTOS_JSON, 'w', encoding='utf-8') as f:
    json.dump(CONCEPTOS, f, ensure_ascii=False, indent=2)

print(f'Created servicios_conceptos.json with {len(CONCEPTOS)} service guides')
for c in CONCEPTOS:
    print(f'  [{c["d"]}] {c["servicio"][:60]}')
