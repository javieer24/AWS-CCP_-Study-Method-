# content_data.py — Contenido de estudio AWS CCP
# Combina el contenido original (Seguridad, Facturacion, etc.)
# con el nuevo contenido T1-T13 (Infraestructura, IAM, EC2, EBS, AMI...)

# ─── QUIZ 1 — Seguridad + Temas T1-T7 ───────────────────────────────────────
# Preguntas originales (1-10): Seguridad y Responsabilidad Compartida
# Preguntas nuevas (11-22): Infraestructura global, IAM, modelos de servicio, EC2 pricing

QUIZ1_DATA = [
    # ── Originales ──────────────────────────────────────────────────────────
    {
        "id": 1,
        "question": "Según el modelo de responsabilidad compartida de AWS, ¿cuál es responsabilidad de AWS?",
        "options": [
            {"id": "A", "text": "Cifrado de datos del cliente en S3"},
            {"id": "B", "text": "Gestión de políticas IAM"},
            {"id": "C", "text": "Gestión y mantenimiento de las Edge Locations"},
            {"id": "D", "text": "Configuración de grupos de seguridad en EC2"}
        ],
        "correct": ["C"],
        "multiple": False,
        "explanation": "AWS es responsable de la seguridad 'del' Cloud, incluyendo infraestructura global: regiones, AZs y Edge Locations. El cifrado, IAM y grupos de seguridad son responsabilidad del cliente."
    },
    {
        "id": 2,
        "question": "¿Qué servicio detecta amenazas monitorizando CloudTrail, VPC Flow Logs y DNS Logs?",
        "options": [
            {"id": "A", "text": "Amazon Inspector"},
            {"id": "B", "text": "AWS Config"},
            {"id": "C", "text": "Amazon GuardDuty"},
            {"id": "D", "text": "AWS Shield Standard"}
        ],
        "correct": ["C"],
        "multiple": False,
        "explanation": "GuardDuty detecta amenazas con ML analizando CloudTrail, VPC Flow Logs y DNS Logs. Inspector evalúa vulnerabilidades en EC2. Config rastrea cambios de configuración. Shield protege contra DDoS."
    },
    {
        "id": 3,
        "question": "Una empresa necesita hardware físico dedicado para operaciones de cifrado. ¿Qué servicio usar?",
        "options": [
            {"id": "A", "text": "AWS KMS"},
            {"id": "B", "text": "AWS CloudHSM"},
            {"id": "C", "text": "AWS Secrets Manager"},
            {"id": "D", "text": "AWS Certificate Manager"}
        ],
        "correct": ["B"],
        "multiple": False,
        "explanation": "CloudHSM es un módulo de seguridad de hardware físico dedicado exclusivamente para el cliente. KMS usa HSMs compartidos gestionados por AWS."
    },
    {
        "id": 4,
        "question": "Para Amazon RDS (servicio gestionado), ¿cuál es responsabilidad del CLIENTE?",
        "options": [
            {"id": "A", "text": "Parchear el SO subyacente"},
            {"id": "B", "text": "Parchear el motor de base de datos"},
            {"id": "C", "text": "Cifrado de los datos almacenados"},
            {"id": "D", "text": "Gestionar el hardware del servidor"}
        ],
        "correct": ["C"],
        "multiple": False,
        "explanation": "En RDS, AWS gestiona SO, motor de BD y hardware. El cliente es responsable de sus propios datos incluyendo el cifrado."
    },
    {
        "id": 5,
        "question": "¿Cuáles recursos protege AWS Shield Advanced?",
        "options": [
            {"id": "A", "text": "Amazon S3, RDS y Lambda"},
            {"id": "B", "text": "EC2, ELB, CloudFront, Route 53 y Global Accelerator"},
            {"id": "C", "text": "EC2, S3 y Elastic Beanstalk"},
            {"id": "D", "text": "CloudFront, WAF y API Gateway"}
        ],
        "correct": ["B"],
        "multiple": False,
        "explanation": "Shield Advanced protege EC2, ELB, CloudFront, Route 53 y Global Accelerator. No cubre S3, Lambda, RDS ni Elastic Beanstalk."
    },
    {
        "id": 6,
        "question": "¿En qué capa OSI opera AWS WAF?",
        "options": [
            {"id": "A", "text": "Capa 3"},
            {"id": "B", "text": "Capa 4"},
            {"id": "C", "text": "Capa 7"},
            {"id": "D", "text": "Capas 3 y 4"}
        ],
        "correct": ["C"],
        "multiple": False,
        "explanation": "WAF opera en capa 7 (Aplicación) monitorizando HTTP/HTTPS. Shield Standard/Advanced protege capas 3 y 4."
    },
    {
        "id": 7,
        "question": "¿Cuál es una responsabilidad COMPARTIDA entre AWS y el cliente?",
        "options": [
            {"id": "A", "text": "Seguridad física de centros de datos"},
            {"id": "B", "text": "Gestión de configuración"},
            {"id": "C", "text": "Cifrado en reposo de datos en S3"},
            {"id": "D", "text": "Disponibilidad de las AZs"}
        ],
        "correct": ["B"],
        "multiple": False,
        "explanation": "La gestión de configuración es compartida: AWS configura su infraestructura, el cliente configura sus SO invitados y aplicaciones."
    },
    {
        "id": 8,
        "question": "¿Qué servicio permite acceso shell seguro a EC2 sin abrir puertos ni usar IPs públicas?",
        "options": [
            {"id": "A", "text": "EC2 Instance Connect"},
            {"id": "B", "text": "AWS Direct Connect"},
            {"id": "C", "text": "AWS Systems Manager Session Manager"},
            {"id": "D", "text": "AWS VPN Client"}
        ],
        "correct": ["C"],
        "multiple": False,
        "explanation": "SSM Session Manager da acceso shell sin abrir puertos de entrada. EC2 Instance Connect requiere el puerto 22 abierto."
    },
    {
        "id": 9,
        "question": "¿Qué servicio descubre datos sensibles (PII) en S3 usando machine learning?",
        "options": [
            {"id": "A", "text": "Amazon GuardDuty"},
            {"id": "B", "text": "Amazon Inspector"},
            {"id": "C", "text": "Amazon Macie"},
            {"id": "D", "text": "AWS Security Hub"}
        ],
        "correct": ["C"],
        "multiple": False,
        "explanation": "Macie usa ML para descubrir PII en S3. GuardDuty detecta amenazas de cuenta. Inspector evalúa vulnerabilidades en EC2/Lambda."
    },
    {
        "id": 10,
        "question": "¿Cuál es responsabilidad del cliente en AWS Lambda?",
        "options": [
            {"id": "A", "text": "Parchear el SO de Lambda"},
            {"id": "B", "text": "Mantener entornos de ejecución"},
            {"id": "C", "text": "Mantener versiones de la función Lambda"},
            {"id": "D", "text": "Configurar infraestructura de red de Lambda"}
        ],
        "correct": ["C"],
        "multiple": False,
        "explanation": "Para Lambda, AWS gestiona toda la infraestructura. El cliente gestiona su código y versiones de sus funciones."
    },
    # ── Nuevas T1-T7 ─────────────────────────────────────────────────────────
    {
        "id": 11,
        "question": "¿Cuál de los siguientes servicios tiene alcance GLOBAL en AWS?",
        "options": [
            {"id": "A", "text": "EC2"},
            {"id": "B", "text": "RDS"},
            {"id": "C", "text": "IAM"},
            {"id": "D", "text": "Lambda"}
        ],
        "correct": ["C"],
        "multiple": False,
        "explanation": "IAM es global: usuarios, grupos y políticas aplican a toda la cuenta sin importar la región. EC2, RDS y Lambda son regionales — debes seleccionar una región al crearlos."
    },
    {
        "id": 12,
        "question": "¿Desde dónde operan CloudFront, Route 53 y WAF para entregar contenido?",
        "options": [
            {"id": "A", "text": "Regiones AWS"},
            {"id": "B", "text": "Zonas de Disponibilidad"},
            {"id": "C", "text": "Edge Locations"},
            {"id": "D", "text": "Subredes VPC"}
        ],
        "correct": ["C"],
        "multiple": False,
        "explanation": "CloudFront, Route 53, WAF y Shield operan desde Edge Locations. NO son Regiones ni AZs — son puntos de entrega de contenido al usuario final con baja latencia."
    },
    {
        "id": 13,
        "question": "Según el modelo de responsabilidad compartida, ¿quién aplica parches al SO de una instancia EC2?",
        "options": [
            {"id": "A", "text": "AWS"},
            {"id": "B", "text": "El cliente"},
            {"id": "C", "text": "Ambos por igual"},
            {"id": "D", "text": "Depende del tipo de instancia"}
        ],
        "correct": ["B"],
        "multiple": False,
        "explanation": "EC2 es IaaS: el cliente gestiona el sistema operativo incluyendo parches. AWS gestiona hardware, hipervisor e infraestructura subyacente."
    },
    {
        "id": 14,
        "question": "Solo quieres gestionar aplicaciones y datos, sin preocuparte del SO ni la infraestructura. ¿Qué modelo Cloud usar?",
        "options": [
            {"id": "A", "text": "IaaS"},
            {"id": "B", "text": "PaaS"},
            {"id": "C", "text": "SaaS"},
            {"id": "D", "text": "On-Premise"}
        ],
        "correct": ["B"],
        "multiple": False,
        "explanation": "PaaS (como Elastic Beanstalk) gestiona por ti el SO, runtime e infraestructura. Solo te ocupas del código y los datos. IaaS (EC2) te da control total del SO."
    },
    {
        "id": 15,
        "question": "¿Qué componente de la infraestructura global AWS se compone de uno o más centros de datos discretos con energía, redes y conectividad redundantes?",
        "options": [
            {"id": "A", "text": "Región"},
            {"id": "B", "text": "Edge Location"},
            {"id": "C", "text": "Zona de Disponibilidad (AZ)"},
            {"id": "D", "text": "VPC"}
        ],
        "correct": ["C"],
        "multiple": False,
        "explanation": "La Zona de Disponibilidad (AZ) se compone de uno o más centros de datos físicos con energía, redes y conectividad redundantes. La Región agrupa varias AZs. Las Edge Locations son puntos de entrega."
    },
    {
        "id": 16,
        "question": "¿Cuál es la mejor práctica para gestionar permisos en AWS IAM?",
        "options": [
            {"id": "A", "text": "Asignar políticas directamente a cada usuario"},
            {"id": "B", "text": "Usar la cuenta root para operaciones diarias"},
            {"id": "C", "text": "Crear grupos y asignar políticas a los grupos"},
            {"id": "D", "text": "Dar permisos de administrador a todos los usuarios"}
        ],
        "correct": ["C"],
        "multiple": False,
        "explanation": "La mejor práctica es crear grupos por función (Admins, Devs) y asignar políticas al grupo. Los usuarios heredan los permisos de su grupo. La cuenta root solo se usa para setup inicial con MFA."
    },
    {
        "id": 17,
        "question": "Un desarrollador quiere automatizar el lanzamiento de instancias EC2 mediante scripts. ¿Qué método de interacción con AWS usar?",
        "options": [
            {"id": "A", "text": "Consola de administración web"},
            {"id": "B", "text": "AWS SDK"},
            {"id": "C", "text": "AWS CLI"},
            {"id": "D", "text": "Consola móvil AWS"}
        ],
        "correct": ["C"],
        "multiple": False,
        "explanation": "AWS CLI es ideal para automatización, scripts y operaciones repetitivas. La Consola es para exploración visual. El SDK integra AWS en aplicaciones de código (Python, Java, etc.)."
    },
    {
        "id": 18,
        "question": "Una empresa financiera necesita control total sobre el servidor físico para compliance y usa licencias propias (BYOL). ¿Qué opción EC2 elegir?",
        "options": [
            {"id": "A", "text": "Instancia Reservada"},
            {"id": "B", "text": "Savings Plans"},
            {"id": "C", "text": "Host Dedicado"},
            {"id": "D", "text": "Instancia Spot"}
        ],
        "correct": ["C"],
        "multiple": False,
        "explanation": "Host Dedicado proporciona un servidor físico completo dedicado. Es el único que permite BYOL y cumplir requisitos de compliance que exigen aislamiento físico total."
    },
    {
        "id": 19,
        "question": "Una startup ejecuta procesamiento por lotes (batch) que tolera interrupciones. ¿Cómo maximizar el ahorro en EC2?",
        "options": [
            {"id": "A", "text": "Instancias Reservadas"},
            {"id": "B", "text": "Savings Plans"},
            {"id": "C", "text": "Bajo Demanda"},
            {"id": "D", "text": "Spot"}
        ],
        "correct": ["D"],
        "multiple": False,
        "explanation": "Spot ofrece hasta 90% de descuento pero pueden interrumpirse. Son ideales para cargas tolerantes a interrupciones: batch, analytics, rendering y ML training."
    },
    {
        "id": 20,
        "question": "Un cliente nuevo no conoce su patrón de uso y no quiere compromiso a largo plazo. ¿Qué opción EC2 usar?",
        "options": [
            {"id": "A", "text": "Instancias Reservadas (1 año)"},
            {"id": "B", "text": "Savings Plans"},
            {"id": "C", "text": "Bajo Demanda"},
            {"id": "D", "text": "Spot"}
        ],
        "correct": ["C"],
        "multiple": False,
        "explanation": "Bajo Demanda es perfecta para patrones desconocidos: no hay compromiso previo, pagas por hora o segundo. Como llegar al hotel sin reserva y pagar precio normal."
    },
    {
        "id": 21,
        "question": "¿Cuál es la diferencia clave entre Host Dedicado e Instancia Dedicada?",
        "options": [
            {"id": "A", "text": "El Host Dedicado es más barato"},
            {"id": "B", "text": "La Instancia Dedicada da control total del servidor físico"},
            {"id": "C", "text": "Host Dedicado da control del servidor físico; Instancia Dedicada solo da aislamiento de hardware"},
            {"id": "D", "text": "Son idénticos con distinto nombre"}
        ],
        "correct": ["C"],
        "multiple": False,
        "explanation": "Host Dedicado: servidor físico completo + control de ubicación → necesitas BYOL o compliance. Instancia Dedicada: aislamiento de hardware respecto a otros clientes, pero sin control del servidor físico."
    },
    {
        "id": 22,
        "question": "¿Qué modelo de Cloud Computing usa Elastic Beanstalk?",
        "options": [
            {"id": "A", "text": "IaaS — Infraestructura como Servicio"},
            {"id": "B", "text": "PaaS — Plataforma como Servicio"},
            {"id": "C", "text": "SaaS — Software como Servicio"},
            {"id": "D", "text": "On-Premise"}
        ],
        "correct": ["B"],
        "multiple": False,
        "explanation": "Elastic Beanstalk es un ejemplo de PaaS: subes tu código y AWS gestiona el SO, runtime, escalado e infraestructura. Tú solo gestionas la aplicación y los datos."
    }
]

# ─── QUIZ 2 — Facturación + Temas T8-T13 ────────────────────────────────────
# Preguntas originales (1-10): Facturación, servicios y conceptos
# Preguntas nuevas (11-20): Escalabilidad, tipos EC2, SSH, EBS, snapshots, AMI

QUIZ2_DATA = [
    # ── Originales ──────────────────────────────────────────────────────────
    {
        "id": 1,
        "question": "¿Qué servicio proporciona informes detallados de costes por hora entregados a un bucket S3?",
        "options": [
            {"id": "A", "text": "AWS Budgets"},
            {"id": "B", "text": "AWS Cost Explorer"},
            {"id": "C", "text": "AWS Cost & Usage Report (CUR)"},
            {"id": "D", "text": "AWS Pricing Calculator"}
        ],
        "correct": ["C"],
        "multiple": False,
        "explanation": "CUR es el más detallado, desglosa costes por hora y los entrega a S3. Cost Explorer es para visualización. Budgets envía alertas. Pricing Calculator estima costes antes de usar AWS."
    },
    {
        "id": 2,
        "question": "Una startup quiere estimar costes antes de crear su cuenta AWS. ¿Qué herramienta usa?",
        "options": [
            {"id": "A", "text": "AWS Cost Explorer"},
            {"id": "B", "text": "AWS Budgets"},
            {"id": "C", "text": "AWS Pricing Calculator"},
            {"id": "D", "text": "AWS Trusted Advisor"}
        ],
        "correct": ["C"],
        "multiple": False,
        "explanation": "Pricing Calculator permite estimar costes sin tener cuenta AWS. Cost Explorer y Budgets requieren cuenta activa con historial de uso."
    },
    {
        "id": 3,
        "question": "¿Qué servicio alerta cuando la PREVISIÓN de costes va a superar el presupuesto (no solo cuando ya lo superó)?",
        "options": [
            {"id": "A", "text": "CloudWatch Billing Alarm"},
            {"id": "B", "text": "AWS Cost Explorer"},
            {"id": "C", "text": "AWS Budgets"},
            {"id": "D", "text": "AWS Cost & Usage Report"}
        ],
        "correct": ["C"],
        "multiple": False,
        "explanation": "Budgets alerta con coste real O previsión. CloudWatch Billing Alarm solo alerta cuando el coste real ya superó el umbral."
    },
    {
        "id": 4,
        "question": "¿Cuáles planes de AWS Support incluyen soporte telefónico 24x7? (Selecciona 2)",
        "options": [
            {"id": "A", "text": "AWS Basic Support"},
            {"id": "B", "text": "AWS Developer Support"},
            {"id": "C", "text": "AWS Business Support"},
            {"id": "D", "text": "AWS Enterprise Support"}
        ],
        "correct": ["C", "D"],
        "multiple": True,
        "explanation": "Solo Business y Enterprise incluyen soporte 24x7 por teléfono, email y chat. Basic no tiene soporte técnico. Developer solo tiene email en horario laboral."
    },
    {
        "id": 5,
        "question": "¿Cuál es la diferencia principal entre RDS Multi-AZ y réplicas de lectura?",
        "options": [
            {"id": "A", "text": "Multi-AZ mejora lectura, réplicas mejoran disponibilidad"},
            {"id": "B", "text": "Multi-AZ mejora disponibilidad con failover automático; réplicas mejoran lectura y pueden usarse para DR inter-región"},
            {"id": "C", "text": "Son lo mismo pero Multi-AZ es más económico"},
            {"id": "D", "text": "Las réplicas solo funcionan en la misma región"}
        ],
        "correct": ["B"],
        "multiple": False,
        "explanation": "Multi-AZ = alta disponibilidad, failover automático, el standby NO recibe lecturas. Réplicas de lectura = escala lectura y pueden usarse para DR inter-región."
    },
    {
        "id": 6,
        "question": "¿Qué tipo de VPC Endpoint conecta tu VPC privadamente a Amazon SQS?",
        "options": [
            {"id": "A", "text": "VPC Gateway Endpoint"},
            {"id": "B", "text": "VPC Interface Endpoint"},
            {"id": "C", "text": "AWS Transit Gateway"},
            {"id": "D", "text": "AWS PrivateLink directo"}
        ],
        "correct": ["B"],
        "multiple": False,
        "explanation": "Gateway Endpoint solo soporta S3 y DynamoDB. Todos los demás servicios como SQS usan Interface Endpoint (PrivateLink)."
    },
    {
        "id": 7,
        "question": "¿Qué distingue a AWS Global Accelerator de Amazon CloudFront?",
        "options": [
            {"id": "A", "text": "CloudFront almacena caché en Edge Locations; Global Accelerator enruta TCP/UDP sin caché con IPs estáticas"},
            {"id": "B", "text": "Global Accelerator sirve contenido estático; CloudFront mejora APIs"},
            {"id": "C", "text": "Son lo mismo pero Global Accelerator es más económico"},
            {"id": "D", "text": "CloudFront usa IPs estáticas; Global Accelerator usa IPs dinámicas"}
        ],
        "correct": ["A"],
        "multiple": False,
        "explanation": "CloudFront = CDN con caché HTTP/HTTPS. Global Accelerator = enruta TCP/UDP sin caché, IPs estáticas, ideal para gaming, IoT, VoIP."
    },
    {
        "id": 8,
        "question": "¿Cuáles clases S3 NO cobran tarifa de recuperación de datos? (Selecciona 2)",
        "options": [
            {"id": "A", "text": "S3 Standard"},
            {"id": "B", "text": "S3 Standard-IA"},
            {"id": "C", "text": "S3 Intelligent-Tiering"},
            {"id": "D", "text": "S3 Glacier Flexible Retrieval"}
        ],
        "correct": ["A", "C"],
        "multiple": True,
        "explanation": "Solo S3 Standard y S3 Intelligent-Tiering no cobran tarifa de recuperación. Standard-IA, One Zone-IA y todas las clases Glacier sí cobran por recuperar datos."
    },
    {
        "id": 9,
        "question": "Diferencia entre AWS Health Dashboard 'Estado del servicio' vs 'Estado de su cuenta':",
        "options": [
            {"id": "A", "text": "'Estado del servicio' muestra estado general para todos; 'Estado de su cuenta' es una vista personalizada de TUS recursos"},
            {"id": "B", "text": "Son lo mismo con diferente nombre"},
            {"id": "C", "text": "Solo el plan Enterprise tiene 'Estado de su cuenta'"},
            {"id": "D", "text": "'Estado del servicio' es en tiempo real; 'Estado de su cuenta' es histórico"}
        ],
        "correct": ["A"],
        "multiple": False,
        "explanation": "'Estado del servicio' = estado global de AWS para todos. 'Estado de su cuenta' = te avisa cuando eventos afectan ESPECÍFICAMENTE tus recursos AWS."
    },
    {
        "id": 10,
        "question": "Estrategia de DR donde se mantiene una pila funcional a capacidad reducida en la región de DR:",
        "options": [
            {"id": "A", "text": "Backup & Restore"},
            {"id": "B", "text": "Pilot Light"},
            {"id": "C", "text": "Warm Standby"},
            {"id": "D", "text": "Multi-site Active-Active"}
        ],
        "correct": ["C"],
        "multiple": False,
        "explanation": "Warm Standby = pila funcional a capacidad reducida, puede recibir tráfico inmediatamente. Pilot Light = solo infraestructura mínima, necesita escalar primero."
    },
    # ── Nuevas T8-T13 ────────────────────────────────────────────────────────
    {
        "id": 11,
        "question": "¿Cuál es el principal beneficio de la elasticidad en AWS?",
        "options": [
            {"id": "A", "text": "Ajustar manualmente los recursos cada semana"},
            {"id": "B", "text": "Aumentar y reducir recursos dinámicamente según la demanda en tiempo real"},
            {"id": "C", "text": "Crear recursos fijos que nunca cambian"},
            {"id": "D", "text": "Aumentar permanentemente la capacidad del servidor"}
        ],
        "correct": ["B"],
        "multiple": False,
        "explanation": "Elasticidad es el ajuste automático de recursos en tiempo real: escala hacia arriba cuando la demanda sube y reduce cuando baja, optimizando costos."
    },
    {
        "id": 12,
        "question": "¿Por qué se recomienda implementar instancias EC2 en múltiples Zonas de Disponibilidad?",
        "options": [
            {"id": "A", "text": "Para aumentar la velocidad de procesamiento de las instancias"},
            {"id": "B", "text": "Para lograr alta disponibilidad ante el fallo de una zona"},
            {"id": "C", "text": "Para reducir los costos de transferencia de red"},
            {"id": "D", "text": "Para que el Auto Scaling funcione correctamente"}
        ],
        "correct": ["B"],
        "multiple": False,
        "explanation": "Desplegar en múltiples AZs garantiza alta disponibilidad: si una AZ falla, las instancias en otras AZs siguen atendiendo el tráfico sin interrupción."
    },
    {
        "id": 13,
        "question": "¿Qué tipo de instancia EC2 deberías usar para una base de datos in-memory con grandes datasets en RAM?",
        "options": [
            {"id": "A", "text": "Compute Optimized"},
            {"id": "B", "text": "Storage Optimized"},
            {"id": "C", "text": "Memory Optimized"},
            {"id": "D", "text": "General Purpose"}
        ],
        "correct": ["C"],
        "multiple": False,
        "explanation": "Memory Optimized está diseñado para grandes datasets en RAM: bases de datos in-memory (Redis, Memcached), analytics en tiempo real y SAP HANA."
    },
    {
        "id": 14,
        "question": "¿Qué puerto usa RDP para conectarse a una instancia Windows EC2?",
        "options": [
            {"id": "A", "text": "22"},
            {"id": "B", "text": "80"},
            {"id": "C", "text": "443"},
            {"id": "D", "text": "3389"}
        ],
        "correct": ["D"],
        "multiple": False,
        "explanation": "RDP (Remote Desktop Protocol) usa el puerto 3389 para Windows. SSH usa 22 (Linux), HTTP usa 80, HTTPS usa 443."
    },
    {
        "id": 15,
        "question": "Un usuario no tiene cliente SSH instalado pero necesita conectarse a una instancia EC2 Linux. ¿Qué herramienta usar?",
        "options": [
            {"id": "A", "text": "PuTTY"},
            {"id": "B", "text": "EC2 Instance Connect"},
            {"id": "C", "text": "RDP Client"},
            {"id": "D", "text": "FTP Client"}
        ],
        "correct": ["B"],
        "multiple": False,
        "explanation": "EC2 Instance Connect funciona directamente desde el navegador web sin necesidad de cliente SSH instalado. Compatible con Mac, Linux y Windows."
    },
    {
        "id": 16,
        "question": "Un volumen EBS está en us-east-1a. ¿Puede adjuntarse directamente a una instancia EC2 en us-east-1b?",
        "options": [
            {"id": "A", "text": "Sí, directamente sin pasos adicionales"},
            {"id": "B", "text": "No, primero hay que hacer un snapshot y restaurarlo en us-east-1b"},
            {"id": "C", "text": "Sí, usando VPC peering entre zonas"},
            {"id": "D", "text": "No, nunca se puede mover un volumen EBS entre zonas"}
        ],
        "correct": ["B"],
        "multiple": False,
        "explanation": "Un volumen EBS está atado a una AZ. Para moverlo: 1) crear snapshot, 2) restaurar el snapshot como nuevo volumen en la AZ destino, 3) adjuntar a la instancia."
    },
    {
        "id": 17,
        "question": "Al terminar (terminate) una instancia EC2, ¿qué ocurre con el volumen EBS raíz por defecto?",
        "options": [
            {"id": "A", "text": "Se conserva siempre automáticamente"},
            {"id": "B", "text": "Se archiva automáticamente en S3 Glacier"},
            {"id": "C", "text": "Se elimina"},
            {"id": "D", "text": "Se convierte en snapshot automáticamente"}
        ],
        "correct": ["C"],
        "multiple": False,
        "explanation": "Por defecto, el volumen EBS raíz tiene 'Delete on Termination' activado y se ELIMINA al terminar la instancia. Los volúmenes adicionales se CONSERVAN por defecto."
    },
    {
        "id": 18,
        "question": "¿Cuál es el uso principal de los EBS Snapshots?",
        "options": [
            {"id": "A", "text": "Aumentar el rendimiento IOPS del volumen"},
            {"id": "B", "text": "Mover datos entre Zonas de Disponibilidad o entre Regiones"},
            {"id": "C", "text": "Reducir el tamaño del volumen EBS"},
            {"id": "D", "text": "Cifrar el volumen automáticamente"}
        ],
        "correct": ["B"],
        "multiple": False,
        "explanation": "Los snapshots son backups point-in-time guardados en S3. Su uso principal es copiar y mover datos entre AZs y Regiones."
    },
    {
        "id": 19,
        "question": "¿Qué servicio AWS automatiza la creación, prueba y distribución de AMIs de EC2?",
        "options": [
            {"id": "A", "text": "AWS Config"},
            {"id": "B", "text": "EC2 Image Builder"},
            {"id": "C", "text": "AWS Systems Manager"},
            {"id": "D", "text": "AWS CloudFormation"}
        ],
        "correct": ["B"],
        "multiple": False,
        "explanation": "EC2 Image Builder automatiza: crea EC2 builder → genera AMI → la prueba → la distribuye. Se puede programar. El servicio es gratuito (solo pagas recursos EC2 usados)."
    },
    {
        "id": 20,
        "question": "Quieres lanzar la misma configuración de EC2 en la región eu-west-1 (actualmente en us-east-1). ¿Qué hacer?",
        "options": [
            {"id": "A", "text": "Copiar el volumen EBS directamente a la nueva región"},
            {"id": "B", "text": "Exportar la instancia a S3 y reimportarla"},
            {"id": "C", "text": "Copiar la AMI a eu-west-1 y lanzar instancias desde ella"},
            {"id": "D", "text": "Usar Route 53 para redirigir el tráfico"}
        ],
        "correct": ["C"],
        "multiple": False,
        "explanation": "Las AMIs están atadas a una región. Para replicar en otra región: 1) copiar la AMI a eu-west-1, 2) lanzar instancias desde esa AMI copiada."
    }
]

# ─── SIMULATOR DATA — Escenarios prácticos (originales, sin cambios) ─────────

SIMULATOR_DATA = [
    {
        "id": 1,
        "scenario": "Una empresa detecta llamadas API sospechosas desde una instancia EC2 comprometida. ¿Qué servicio AWS lo detectó automáticamente?",
        "options": [
            {"id": "A", "text": "Amazon Inspector"},
            {"id": "B", "text": "Amazon GuardDuty"},
            {"id": "C", "text": "AWS Config"},
            {"id": "D", "text": "Amazon Macie"}
        ],
        "correct": ["B"],
        "multiple": False,
        "explanation": "GuardDuty analiza CloudTrail y VPC Flow Logs con ML para detectar actividad maliciosa como llamadas API sospechosas desde instancias comprometidas."
    },
    {
        "id": 2,
        "scenario": "El equipo de finanzas quiere recibir una alerta si el gasto supera $5,000 O si la previsión indica que lo superará este mes.",
        "options": [
            {"id": "A", "text": "CloudWatch Billing Alarm"},
            {"id": "B", "text": "AWS Cost Explorer"},
            {"id": "C", "text": "AWS Budgets"},
            {"id": "D", "text": "AWS Cost & Usage Report"}
        ],
        "correct": ["C"],
        "multiple": False,
        "explanation": "Budgets puede alertar tanto con coste real como con previsión. CloudWatch Billing Alarm solo alerta cuando el coste real ya superó el umbral definido."
    },
    {
        "id": 3,
        "scenario": "Necesitas conectar tu VPC privadamente a Amazon SQS sin que el tráfico pase por Internet.",
        "options": [
            {"id": "A", "text": "VPC Gateway Endpoint"},
            {"id": "B", "text": "VPC Interface Endpoint"},
            {"id": "C", "text": "AWS Transit Gateway"},
            {"id": "D", "text": "AWS Direct Connect"}
        ],
        "correct": ["B"],
        "multiple": False,
        "explanation": "Gateway Endpoint solo funciona con S3 y DynamoDB. Para SQS y otros servicios se necesita Interface Endpoint (basado en AWS PrivateLink)."
    },
    {
        "id": 4,
        "scenario": "Una empresa de salud necesita almacenar archivos médicos por 10 años. Los archivos se consultan solo 1-2 veces al año. Buscan el menor costo posible.",
        "options": [
            {"id": "A", "text": "S3 Standard-IA"},
            {"id": "B", "text": "S3 Glacier Flexible Retrieval"},
            {"id": "C", "text": "S3 Glacier Deep Archive"},
            {"id": "D", "text": "S3 One Zone-IA"}
        ],
        "correct": ["C"],
        "multiple": False,
        "explanation": "S3 Glacier Deep Archive es la clase más económica para retención 7-10+ años. Recuperación 12-48 horas, aceptable para acceso anual."
    },
    {
        "id": 5,
        "scenario": "Un juego online necesita latencia ultra-baja globalmente, soporta protocolo UDP y requiere IPs estáticas para la lista blanca del firewall.",
        "options": [
            {"id": "A", "text": "Amazon CloudFront"},
            {"id": "B", "text": "AWS Global Accelerator"},
            {"id": "C", "text": "Route 53 latency routing"},
            {"id": "D", "text": "S3 Transfer Acceleration"}
        ],
        "correct": ["B"],
        "multiple": False,
        "explanation": "Global Accelerator es ideal para gaming (UDP), IoT y VoIP. Ofrece IPs estáticas anycast y enruta por la red global de AWS. CloudFront solo soporta HTTP/HTTPS con caché."
    },
    {
        "id": 6,
        "scenario": "El equipo de seguridad quiere encontrar automáticamente números de tarjetas de crédito y datos personales en los buckets S3 de la empresa.",
        "options": [
            {"id": "A", "text": "Amazon GuardDuty"},
            {"id": "B", "text": "Amazon Inspector"},
            {"id": "C", "text": "Amazon Macie"},
            {"id": "D", "text": "AWS Security Hub"}
        ],
        "correct": ["C"],
        "multiple": False,
        "explanation": "Amazon Macie usa machine learning para descubrir y proteger datos sensibles (PII, números de tarjeta, etc.) específicamente en Amazon S3."
    },
    {
        "id": 7,
        "scenario": "Una startup quiere estimar cuánto costaría su infraestructura en AWS antes de crear su cuenta.",
        "options": [
            {"id": "A", "text": "AWS Cost Explorer"},
            {"id": "B", "text": "AWS Budgets"},
            {"id": "C", "text": "AWS Trusted Advisor"},
            {"id": "D", "text": "AWS Pricing Calculator"}
        ],
        "correct": ["D"],
        "multiple": False,
        "explanation": "AWS Pricing Calculator permite estimar costes sin necesidad de tener una cuenta AWS activa. Cost Explorer y Budgets requieren cuenta activa con historial de uso."
    },
    {
        "id": 8,
        "scenario": "Una empresa tiene 20 VPCs en diferentes cuentas que necesitan comunicarse entre sí y también conectarse al data center on-premise de forma eficiente.",
        "options": [
            {"id": "A", "text": "VPC Peering entre todas las VPCs"},
            {"id": "B", "text": "AWS Transit Gateway + Direct Connect"},
            {"id": "C", "text": "Site-to-Site VPN para cada VPC"},
            {"id": "D", "text": "AWS PrivateLink"}
        ],
        "correct": ["B"],
        "multiple": False,
        "explanation": "Transit Gateway actúa como hub central eliminando la complejidad del VPC Peering. Combinado con Direct Connect conecta también con on-premise. 20 VPCs con peering serían 190 conexiones."
    },
    {
        "id": 9,
        "scenario": "La base de datos RDS debe continuar operando automáticamente sin intervención manual si la Availability Zone principal falla, manteniendo el mismo endpoint.",
        "options": [
            {"id": "A", "text": "Read Replica en otra AZ"},
            {"id": "B", "text": "RDS Multi-AZ con standby"},
            {"id": "C", "text": "RDS Multi-Region"},
            {"id": "D", "text": "Aurora Global Database"}
        ],
        "correct": ["B"],
        "multiple": False,
        "explanation": "RDS Multi-AZ realiza failover automático a la instancia standby y el endpoint DNS no cambia, por lo que las aplicaciones se reconectan sin cambios de configuración."
    },
    {
        "id": 10,
        "scenario": "El CISO necesita una vista consolidada de todos los hallazgos de seguridad de GuardDuty, Inspector y Macie en un solo lugar.",
        "options": [
            {"id": "A", "text": "AWS CloudTrail"},
            {"id": "B", "text": "Amazon CloudWatch"},
            {"id": "C", "text": "AWS Security Hub"},
            {"id": "D", "text": "AWS Config"}
        ],
        "correct": ["C"],
        "multiple": False,
        "explanation": "AWS Security Hub centraliza y normaliza hallazgos de múltiples servicios de seguridad AWS (GuardDuty, Inspector, Macie, etc.) en una sola vista con puntaje de seguridad."
    },
    {
        "id": 11,
        "scenario": "Un sitio web estático está alojado en S3 en una región de Asia. Los usuarios en Europa y América se quejan de lentitud al cargar la página.",
        "options": [
            {"id": "A", "text": "S3 Transfer Acceleration"},
            {"id": "B", "text": "Amazon CloudFront"},
            {"id": "C", "text": "AWS Global Accelerator"},
            {"id": "D", "text": "Route 53 geolocation routing"}
        ],
        "correct": ["B"],
        "multiple": False,
        "explanation": "CloudFront es el CDN de AWS. Almacena en caché el contenido estático en Edge Locations globales (más de 400), reduciendo drásticamente la latencia para usuarios en cualquier región."
    },
    {
        "id": 12,
        "scenario": "El equipo de DevOps quiere gestionar instancias EC2 y servidores on-premise desde una sola interfaz sin necesidad de abrir el puerto SSH (22).",
        "options": [
            {"id": "A", "text": "AWS OpsWorks"},
            {"id": "B", "text": "AWS CloudFormation"},
            {"id": "C", "text": "AWS Systems Manager"},
            {"id": "D", "text": "AWS CodeDeploy"}
        ],
        "correct": ["C"],
        "multiple": False,
        "explanation": "AWS Systems Manager permite gestión centralizada de EC2 e instancias on-premise. Session Manager permite acceso shell seguro sin necesidad del puerto 22."
    }
]

# ─── GUÍA COMPARATIVA — Originales + nuevas T1-T13 ───────────────────────────

VSGUIDE_DATA = [
    # ── Originales ──────────────────────────────────────────────────────────
    {
        "id": 1,
        "title": "Cost Explorer vs Budgets vs CUR vs Pricing Calculator",
        "items": [
            {"name": "Cost Explorer", "description": "Visualiza y analiza costes históricos. Requiere cuenta activa.", "use_case": "Análisis de tendencias de gasto", "color": "blue"},
            {"name": "AWS Budgets", "description": "Alertas por coste real O previsión. Requiere cuenta activa.", "use_case": "Alertas proactivas de presupuesto", "color": "yellow"},
            {"name": "Cost & Usage Report (CUR)", "description": "Informe más detallado, desglosa por hora, entrega a S3.", "use_case": "Análisis granular y herramientas BI", "color": "green"},
            {"name": "Pricing Calculator", "description": "Estima costes SIN necesidad de cuenta AWS.", "use_case": "Planificación pre-migración", "color": "purple"}
        ]
    },
    {
        "id": 2,
        "title": "GuardDuty vs Inspector vs Macie vs Config",
        "items": [
            {"name": "GuardDuty", "description": "Detecta amenazas con ML analizando CloudTrail, VPC Flow Logs y DNS.", "use_case": "Detección de cuentas comprometidas", "color": "red"},
            {"name": "Inspector", "description": "Evalúa vulnerabilidades en EC2, Lambda y ECR.", "use_case": "Vulnerabilidades de instancias y código", "color": "orange"},
            {"name": "Macie", "description": "Descubre datos sensibles (PII) en S3 con ML.", "use_case": "Protección de datos en S3", "color": "pink"},
            {"name": "AWS Config", "description": "Rastrea cambios de configuración y cumplimiento.", "use_case": "Auditoría de configuración", "color": "teal"}
        ]
    },
    {
        "id": 3,
        "title": "Shield Standard vs Shield Advanced vs WAF",
        "items": [
            {"name": "Shield Standard", "description": "Protección DDoS básica, gratuita, automática para todos.", "use_case": "Capa 3 y 4, incluido por defecto", "color": "blue"},
            {"name": "Shield Advanced", "description": "DDoS avanzado, cobertura EC2/ELB/CloudFront/Route53/GA. $3,000/mes.", "use_case": "Protección enterprise contra DDoS", "color": "red"},
            {"name": "AWS WAF", "description": "Firewall capa 7 (HTTP/HTTPS). Filtra IPs, SQL injection, XSS.", "use_case": "Protección de aplicaciones web", "color": "orange"}
        ]
    },
    {
        "id": 4,
        "title": "CloudFront vs Global Accelerator vs S3 Transfer Acceleration",
        "items": [
            {"name": "CloudFront", "description": "CDN con caché HTTP/HTTPS en 400+ Edge Locations.", "use_case": "Contenido web estático/dinámico con caché", "color": "blue"},
            {"name": "Global Accelerator", "description": "Enruta TCP/UDP sin caché. IPs estáticas. Red global AWS.", "use_case": "Gaming, IoT, VoIP — baja latencia global", "color": "purple"},
            {"name": "S3 Transfer Acceleration", "description": "Acelera subidas a S3 usando Edge Locations.", "use_case": "Uploads de archivos grandes a S3", "color": "green"}
        ]
    },
    {
        "id": 5,
        "title": "VPC Gateway Endpoint vs VPC Interface Endpoint",
        "items": [
            {"name": "Gateway Endpoint", "description": "Solo S3 y DynamoDB. Gratuito. Modifica tabla de rutas.", "use_case": "Acceso privado a S3 o DynamoDB", "color": "blue"},
            {"name": "Interface Endpoint (PrivateLink)", "description": "Todos los demás servicios AWS. Tiene costo. Crea ENI.", "use_case": "Acceso privado a SQS, SNS, etc.", "color": "orange"}
        ]
    },
    {
        "id": 6,
        "title": "Site-to-Site VPN vs Direct Connect vs Transit Gateway",
        "items": [
            {"name": "Site-to-Site VPN", "description": "Conexión cifrada sobre Internet. Rápido de configurar.", "use_case": "Conexión on-premise rápida y económica", "color": "green"},
            {"name": "Direct Connect", "description": "Línea física dedicada. Baja latencia, mayor ancho de banda.", "use_case": "Cargas críticas con alta transferencia", "color": "blue"},
            {"name": "Transit Gateway", "description": "Hub central para conectar múltiples VPCs y on-premise.", "use_case": "Arquitecturas multi-VPC complejas", "color": "purple"}
        ]
    },
    {
        "id": 7,
        "title": "RDS Multi-AZ vs Read Replicas",
        "items": [
            {"name": "Multi-AZ", "description": "Alta disponibilidad con failover automático. Standby NO recibe lecturas.", "use_case": "Protección contra falla de AZ", "color": "blue"},
            {"name": "Read Replicas", "description": "Escala lecturas. Puede usarse para DR inter-región.", "use_case": "Escalabilidad de lectura y DR", "color": "green"}
        ]
    },
    {
        "id": 8,
        "title": "Clases de almacenamiento S3",
        "items": [
            {"name": "S3 Standard", "description": "Alta disponibilidad (99.99%). Sin tarifa de recuperación.", "use_case": "Datos de acceso frecuente", "color": "blue"},
            {"name": "S3 Intelligent-Tiering", "description": "Mueve automáticamente entre tiers. Sin tarifa de recuperación.", "use_case": "Datos con patrones de acceso variables", "color": "purple"},
            {"name": "S3 Standard-IA", "description": "Menor costo de almacenamiento. Tarifa de recuperación.", "use_case": "Datos accedidos 1 vez/mes o menos", "color": "yellow"},
            {"name": "S3 One Zone-IA", "description": "Una sola AZ. 20% más barato que Standard-IA.", "use_case": "Datos reproducibles no críticos", "color": "orange"},
            {"name": "S3 Glacier Instant Retrieval", "description": "Recuperación en milisegundos. Datos accedidos trimestralmente.", "use_case": "Archivos de acceso trimestral", "color": "teal"},
            {"name": "S3 Glacier Flexible Retrieval", "description": "Recuperación en minutos u horas. Antes S3 Glacier.", "use_case": "Backups con recuperación flexible", "color": "green"},
            {"name": "S3 Glacier Deep Archive", "description": "Más barato. Recuperación 12-48h. Para retención 7-10+ años.", "use_case": "Archivos regulatorios a largo plazo", "color": "red"}
        ]
    },
    {
        "id": 9,
        "title": "Planes de soporte AWS",
        "items": [
            {"name": "Basic", "description": "Gratis. Solo documentación y foros.", "use_case": "Cuentas personales o exploración", "color": "gray"},
            {"name": "Developer", "description": "Desde $29/mes. Email en horario laboral.", "use_case": "Ambientes de desarrollo", "color": "blue"},
            {"name": "Business", "description": "Desde $100/mes. Soporte 24x7 por teléfono/email/chat.", "use_case": "Cargas de producción", "color": "yellow"},
            {"name": "Enterprise", "description": "Desde $15,000/mes. TAM dedicado. SLA 15min crítico.", "use_case": "Negocios críticos enterprise", "color": "orange"}
        ]
    },
    {
        "id": 10,
        "title": "Estrategias de Disaster Recovery",
        "items": [
            {"name": "Backup & Restore", "description": "Solo backups. RTO/RPO en horas. Más económico.", "use_case": "Datos no críticos, presupuesto ajustado", "color": "gray"},
            {"name": "Pilot Light", "description": "Infraestructura mínima activa. Necesita escalar en DR.", "use_case": "Balance costo/velocidad de recuperación", "color": "yellow"},
            {"name": "Warm Standby", "description": "Pila funcional a capacidad reducida. Tráfico inmediato.", "use_case": "RTO en minutos, costo moderado", "color": "orange"},
            {"name": "Multi-site Active-Active", "description": "Plena capacidad en 2+ regiones. RTO/RPO casi cero.", "use_case": "Sistemas críticos, costo más alto", "color": "red"}
        ]
    },
    # ── Nuevas T1-T13 ────────────────────────────────────────────────────────
    {
        "id": 11,
        "title": "Servicios Globales vs Regionales",
        "items": [
            {"name": "IAM (Global)", "description": "Usuarios, grupos, roles y políticas aplican a toda la cuenta sin importar la región.", "use_case": "Gestión de identidades y accesos a nivel de cuenta", "color": "blue"},
            {"name": "Route 53 / CloudFront (Global/Edge)", "description": "Route 53 es global. CloudFront opera desde Edge Locations, no desde Regiones ni AZs.", "use_case": "DNS global y entrega de contenido desde Edge", "color": "green"},
            {"name": "EC2, RDS, Lambda (Regionales)", "description": "La mayoría de servicios AWS son regionales: debes seleccionar una región al crearlos.", "use_case": "Cómputo, bases de datos y serverless por región", "color": "gray"},
            {"name": "WAF, Shield (Edge/Global)", "description": "WAF y Shield operan desde Edge Locations junto a CloudFront y Route 53.", "use_case": "Protección en el borde de la red", "color": "orange"}
        ]
    },
    {
        "id": 12,
        "title": "Responsabilidad Compartida: AWS vs Cliente por tipo de servicio",
        "items": [
            {"name": "AWS gestiona siempre", "description": "Hardware, software subyacente, hipervisor, redes físicas, Regiones, AZs, Edge Locations.", "use_case": "Seguridad 'DEL' cloud — infraestructura global", "color": "blue"},
            {"name": "Cliente en EC2 (IaaS)", "description": "SO invitado, parches, Security Groups, cifrado, datos, IAM.", "use_case": "Máxima responsabilidad del cliente", "color": "red"},
            {"name": "Cliente en RDS/S3 (managed)", "description": "Solo datos e IAM. AWS gestiona SO, motor de BD y hardware.", "use_case": "Responsabilidad reducida del cliente", "color": "yellow"},
            {"name": "Cliente en Lambda (serverless)", "description": "Solo el código y versiones de funciones. AWS gestiona todo lo demás.", "use_case": "Mínima responsabilidad del cliente", "color": "green"}
        ]
    },
    {
        "id": 13,
        "title": "IaaS vs PaaS vs SaaS",
        "items": [
            {"name": "IaaS — EC2", "description": "Tú gestionas: SO, parches, runtime, apps, datos. AWS gestiona: virtualización, hardware, red física.", "use_case": "Control total del SO — servidores virtuales", "color": "red"},
            {"name": "PaaS — Elastic Beanstalk", "description": "Tú gestionas: apps y datos. AWS gestiona: SO, runtime, infraestructura, escalado.", "use_case": "Solo apps y datos — sin gestionar infraestructura", "color": "yellow"},
            {"name": "SaaS — Rekognition, Gmail", "description": "Tú gestionas: solo el uso del servicio / tus datos. AWS gestiona todo lo demás.", "use_case": "Usar el servicio directamente sin infraestructura", "color": "green"}
        ]
    },
    {
        "id": 14,
        "title": "Región vs Zona de Disponibilidad vs Edge Location",
        "items": [
            {"name": "Región", "description": "Área geográfica grande (ej: us-east-1). Contiene 2 o más AZs.", "use_case": "Seleccionar dónde desplegar tus recursos", "color": "blue"},
            {"name": "Zona de Disponibilidad (AZ)", "description": "Uno o más centros de datos físicos con energía, redes y conectividad redundantes e independientes.", "use_case": "Alta disponibilidad: desplegar en múltiples AZs", "color": "orange"},
            {"name": "Edge Location", "description": "Punto de presencia (PoP) para CloudFront, Route 53, WAF y Shield. NO es Región ni AZ.", "use_case": "Entrega de contenido al usuario final con baja latencia", "color": "purple"}
        ]
    },
    {
        "id": 15,
        "title": "IAM: Usuarios vs Grupos vs Roles vs Políticas",
        "items": [
            {"name": "Usuario IAM", "description": "Una identidad por persona física. Credenciales permanentes (clave acceso o contraseña).", "use_case": "Acceso de personas — un usuario por persona", "color": "blue"},
            {"name": "Grupo IAM", "description": "Agrupa usuarios por función (Admins, Devs). Políticas se asignan al grupo, no al usuario.", "use_case": "Gestión de permisos por función de trabajo", "color": "green"},
            {"name": "Política JSON", "description": "Documento JSON que define permisos (Allow/Deny). Se adjunta a usuarios, grupos o roles.", "use_case": "Definir qué acciones se permiten sobre qué recursos", "color": "yellow"},
            {"name": "Rol IAM", "description": "Identidad para servicios AWS (EC2 accediendo a S3). Credenciales temporales. No es para personas.", "use_case": "Dar permisos a servicios AWS para acceder a otros servicios", "color": "orange"}
        ]
    },
    {
        "id": 16,
        "title": "Consola Web vs AWS CLI vs AWS SDK",
        "items": [
            {"name": "Consola de Administración", "description": "Interfaz web visual. Todos los servicios AWS. Fácil de explorar.", "use_case": "Exploración, configuración manual, aprendizaje", "color": "blue"},
            {"name": "AWS CLI", "description": "Línea de comandos. Scripts y automatización. Acceso a APIs desde terminal.", "use_case": "Scripts, automatización, operaciones repetitivas", "color": "green"},
            {"name": "AWS SDK", "description": "APIs en código (Python, Java, .NET, etc.). Integra AWS en tus aplicaciones.", "use_case": "Integrar AWS en aplicaciones — acceso programático", "color": "purple"}
        ]
    },
    {
        "id": 17,
        "title": "EC2 Pricing: Cuándo usar cada opción",
        "items": [
            {"name": "Bajo Demanda", "description": "Sin descuento. Sin compromiso. Pagas por hora/segundo.", "use_case": "Patrón desconocido, app nueva, corto plazo", "color": "gray"},
            {"name": "Reservada (1-3 años)", "description": "Hasta 72% descuento. Tipo/región fijos.", "use_case": "Uso constante predecible: bases de datos, 24/7", "color": "blue"},
            {"name": "Spot", "description": "Hasta 90% descuento. Puede interrumpirse con 2 min de aviso.", "use_case": "Batch, analytics, ML — tolerante a interrupciones", "color": "yellow"},
            {"name": "Host Dedicado", "description": "El más caro. Servidor físico completo. Control total.", "use_case": "BYOL, compliance, regulaciones de servidor físico", "color": "red"}
        ]
    },
    {
        "id": 18,
        "title": "Escalabilidad vs Elasticidad — Vertical vs Horizontal",
        "items": [
            {"name": "Escalabilidad Vertical", "description": "Más potencia a la MISMA instancia (scale up): más CPU, más RAM.", "use_case": "Bases de datos que no escalan horizontalmente", "color": "blue"},
            {"name": "Escalabilidad Horizontal", "description": "MÁS instancias en paralelo (scale out). Necesita Load Balancer.", "use_case": "Aplicaciones web stateless — distribuir la carga", "color": "green"},
            {"name": "Elasticidad", "description": "Ajuste AUTOMÁTICO en tiempo real según la demanda. EC2 Auto Scaling.", "use_case": "Respuesta automática a picos de tráfico", "color": "orange"},
            {"name": "Alta Disponibilidad", "description": "Múltiples AZs activas. Si una falla, el tráfico se redirige.", "use_case": "Sistemas que no pueden tener downtime", "color": "purple"}
        ]
    },
    {
        "id": 19,
        "title": "EBS: Volumen Root vs Adicional vs Snapshot",
        "items": [
            {"name": "Volumen Root", "description": "SO de la instancia. Delete on Termination ACTIVADO por defecto. Se borra al terminar.", "use_case": "Sistema operativo y software base", "color": "red"},
            {"name": "Volúmenes Adicionales", "description": "Datos extra. Delete on Termination DESACTIVADO por defecto. Se conservan al terminar.", "use_case": "Datos de aplicaciones, logs, bases de datos locales", "color": "green"},
            {"name": "EBS Snapshot", "description": "Backup point-in-time en S3. Copiable entre AZs y Regiones.", "use_case": "Mover datos entre zonas, backups, copias inter-región", "color": "blue"},
            {"name": "Snapshot Archive", "description": "75% más barato que snapshot estándar. Restauración: 24-72 horas.", "use_case": "Archivos de larga retención sin necesidad de restaurar rápido", "color": "yellow"}
        ]
    },
    {
        "id": 20,
        "title": "AMI: Pública vs Propia vs Marketplace + EC2 Image Builder",
        "items": [
            {"name": "AMI Pública (AWS)", "description": "Proporcionada por AWS: Amazon Linux, Windows Server, Ubuntu.", "use_case": "Punto de partida rápido con SO limpio", "color": "blue"},
            {"name": "AMI Propia", "description": "La creas tú. SO + software + configuración preinstalada. Atada a una región.", "use_case": "Lanzar instancias idénticas rápidamente", "color": "green"},
            {"name": "AMI Marketplace", "description": "Creada por terceros. Puede tener costo adicional. Software preconfigurado.", "use_case": "Software comercial preconfigurado (firewalls, DBs)", "color": "orange"},
            {"name": "EC2 Image Builder", "description": "Automatiza creación, prueba y distribución de AMIs. Servicio gratuito.", "use_case": "Pipeline automatizado de AMIs actualizadas", "color": "purple"}
        ]
    }
]

# ─── MEMO CARDS — Originales + nuevas T1-T13 ─────────────────────────────────

MEMOCARDS_DATA = [
    # ── Originales ──────────────────────────────────────────────────────────
    {
        "id": 1,
        "title": "CloudWatch vs CloudTrail vs Config",
        "content": "CloudWatch = MÉTRICAS y logs (¿qué pasa ahora?)\nCloudTrail = AUDITORÍA de API (¿quién hizo qué y cuándo?)\nConfig = CONFIGURACIÓN (¿cómo estaba configurado antes vs ahora?)",
        "mnemonic": "Watch → Rendimiento | Trail → Historial | Config → Estado",
        "color": "blue"
    },
    {
        "id": 2,
        "title": "VPC Endpoints: Gateway vs Interface",
        "content": "Gateway Endpoint = Solo S3 y DynamoDB (gratuito)\nInterface Endpoint = TODO LO DEMÁS (tiene costo)\n\nRegla: Si no es S3 ni DynamoDB → Interface Endpoint (PrivateLink)",
        "mnemonic": "G de Gateway = Gratis pero solo para S3 y DynamoDB",
        "color": "green"
    },
    {
        "id": 3,
        "title": "EC2: Tipos de instancias por precio",
        "content": "On-Demand = Precio normal, sin compromiso\nReserved (1-3 años) = Hasta 72% descuento, carga constante\nSpot = Hasta 90% descuento, puede interrumpirse\nDedicated Host = Hardware físico dedicado, compliance",
        "mnemonic": "Precio: Dedicated > On-Demand > Reserved > Spot",
        "color": "purple"
    },
    {
        "id": 4,
        "title": "Shield Advanced: Recursos cubiertos",
        "content": "EC2 ✓\nELB (Elastic Load Balancer) ✓\nCloudFront ✓\nRoute 53 ✓\nGlobal Accelerator ✓\n\nS3 ✗ | Lambda ✗ | RDS ✗",
        "mnemonic": "Recuerda: EC2, ELB, CF, R53, GA — los 5 recursos de Shield Advanced",
        "color": "red"
    },
    {
        "id": 5,
        "title": "RDS Multi-AZ vs Read Replicas",
        "content": "Multi-AZ = ALTA DISPONIBILIDAD\n• Failover automático\n• Standby NO recibe lecturas\n• Mismo endpoint tras failover\n\nRead Replicas = ESCALABILIDAD DE LECTURA\n• Múltiples réplicas\n• Sí reciben tráfico de lectura\n• Pueden estar en otras regiones (DR)",
        "mnemonic": "Multi-AZ = HA (High Availability) | Replicas = Scale Read",
        "color": "teal"
    },
    {
        "id": 6,
        "title": "Health Dashboard: Servicio vs Cuenta",
        "content": "Estado del servicio = TODOS los usuarios de AWS\n→ ¿Hay problemas en us-east-1 hoy?\n\nEstado de su cuenta (PHD) = TUS recursos específicos\n→ ¿TU instancia EC2 está afectada?",
        "mnemonic": "PHD (Personal Health Dashboard) = Personal = TU cuenta",
        "color": "yellow"
    },
    {
        "id": 7,
        "title": "Estrategias DR por costo y velocidad",
        "content": "← Más barato / Más lento ────── Más caro / Más rápido →\n\nBackup & Restore → Pilot Light → Warm Standby → Multi-site Active-Active\n\nRTO: Horas → Horas → Minutos → Segundos",
        "mnemonic": "B-P-W-M: 'Buenas Prácticas Well-designed Multi-region'",
        "color": "orange"
    },
    {
        "id": 8,
        "title": "Servicios Globales vs Regionales",
        "content": "GLOBALES (no están en una región específica):\nIAM | Route 53 | CloudFront | WAF | Shield | Organizations\n\nREGIONALES (debes seleccionar región):\nEC2 | S3 | RDS | Lambda | VPC | ELB | SQS | SNS",
        "mnemonic": "Globales son 'el control': IAM, DNS (R53), CDN (CF)",
        "color": "indigo"
    },
    # ── Nuevas T1-T13 ────────────────────────────────────────────────────────
    {
        "id": 9,
        "title": "Responsabilidad Compartida: La Regla",
        "content": "AWS = Seguridad 'DEL' cloud:\n- Hardware, hipervisor, Regiones, AZs, Edge Locations\n\nCLIENTE = Seguridad 'EN' el cloud:\n- Datos, IAM, SO invitado (EC2), Security Groups, cifrado\n\nRegla por servicio:\n- EC2 (IaaS) = cliente cuida SO + parches\n- RDS/S3 (managed) = cliente solo cuida datos e IAM\n- Lambda = cliente solo cuida su código",
        "mnemonic": "DEL = AWS (física) | EN = Cliente (datos, identidades, SO)",
        "color": "green"
    },
    {
        "id": 10,
        "title": "IaaS / PaaS / SaaS",
        "content": "IaaS (EC2): controlas SO, parches, runtime, apps, datos\n→ Máximo control, máxima responsabilidad\n\nPaaS (Elastic Beanstalk): controlas apps y datos\n→ AWS gestiona SO, runtime e infraestructura\n\nSaaS (Rekognition, Gmail): solo usas el servicio\n→ Mínimo control, mínima responsabilidad",
        "mnemonic": "Regla: 'Solo apps y datos' = PaaS | 'Control SO' = IaaS | 'Solo usar' = SaaS",
        "color": "purple"
    },
    {
        "id": 11,
        "title": "Región / AZ / Edge Location",
        "content": "REGIÓN: Área geográfica (ej: us-east-1)\n→ Contiene 2+ AZs\n\nZONA DE DISPONIBILIDAD (AZ): uno o más centros de datos físicos discretos\n→ Con energía, redes y conectividad REDUNDANTES e INDEPENDIENTES\n→ Esta es la respuesta a 'centros de datos discretos'\n\nEDGE LOCATION: Punto de presencia para CloudFront, Route 53, WAF\n→ NO es Región ni AZ. Solo entrega de contenido",
        "mnemonic": "Región > AZ > Edge. 'Centros de datos discretos' = AZ. Edge solo entrega.",
        "color": "teal"
    },
    {
        "id": 12,
        "title": "IAM: Jerarquía y Mejores Prácticas",
        "content": "ROOT: solo crear cuenta + activar MFA. NUNCA en operaciones diarias\n\nUsuario IAM → uno por persona\nGrupo → agrupa usuarios por función\nPolítica JSON → se asigna al GRUPO (no al usuario directo)\nRol → para servicios AWS (EC2 accede a S3), no para personas\n\nPrincipio de mínimo privilegio: solo permisos necesarios",
        "mnemonic": "Políticas van a GRUPOS. Roles son para SERVICIOS. Root solo para setup inicial.",
        "color": "red"
    },
    {
        "id": 13,
        "title": "Opciones de Precio EC2 — Analogía del Hotel",
        "content": "On-Demand = llegas sin reserva, pagas precio completo\nReservada = reservas con anticipación (1-3 años), gran descuento\nSavings Plans = pago fijo $/hora, flexible en tipo/región\nSpot = subastas de habitaciones vacías, te pueden echar\nHost Dedicado = reservas el edificio entero (BYOL/compliance)",
        "mnemonic": "Spot = máximo ahorro interrumpible | Reserved = carga predecible | On-Demand = sin compromiso | Dedicated = BYOL",
        "color": "orange"
    },
    {
        "id": 14,
        "title": "EBS: Características Clave",
        "content": "Analogía: 'memoria USB de red' adjunta a EC2\n\n- Atada a UNA AZ (no se mueve directamente)\n- Persiste datos aunque se DETENGA la instancia\n- Facturación por capacidad provisionada, no por uso\n\nDelete on Termination:\n- Volumen ROOT: se BORRA por defecto\n- Volúmenes adicionales: se CONSERVAN por defecto\n\nPara mover entre AZs: snapshot → restaurar en AZ destino",
        "mnemonic": "EBS atado a UNA AZ. Root se borra al terminar. Adicional se conserva.",
        "color": "blue"
    },
    {
        "id": 15,
        "title": "Puertos Clásicos y Conexión EC2",
        "content": "21 = FTP\n22 = SSH (Linux) y SFTP\n80 = HTTP\n443 = HTTPS\n3389 = RDP (Windows)\n\nMétodos de conexión a EC2:\n- SSH: Mac, Linux, Windows 10+\n- PuTTY: Windows antiguo\n- EC2 Instance Connect: TODOS los SO desde el browser\n\nTimeout SSH = Security Group (puerto 22 cerrado)\nConnection refused = SSH no corre en la instancia",
        "mnemonic": "22=SSH | 3389=RDP | EC2 Instance Connect = browser, sin cliente SSH.",
        "color": "yellow"
    },
    {
        "id": 16,
        "title": "AMI y EC2 Image Builder",
        "content": "AMI = plantilla completa: SO + software + configuración\n- Arranque más rápido (software preempaquetado)\n- Atada a una REGIÓN (se puede copiar entre regiones)\n\n3 tipos: Pública (AWS) | Propia | Marketplace (terceros)\n\nEC2 Image Builder:\n- Automatiza: crear → probar → distribuir AMIs\n- Servicio GRATUITO (pagas solo EC2 y storage usados)",
        "mnemonic": "AMI atada a REGIÓN. Para otra región: copiar la AMI. Image Builder es gratuito.",
        "color": "indigo"
    }
]
