# Servicio Acortador de URLs

Un servicio de acortamiento de URLs basado en Python que utiliza la API de is.gd para convertir URLs largas en versiones acortadas. Este servicio está diseñado para el procesamiento por lotes de URLs desde un archivo de texto y genera resultados en un formato estandarizado.

## Arquitectura

- **Lenguaje**: Python 3.11+
- **Dependencias**: Solo la librería requests
- **API**: API REST de is.gd (sin SDK de Python utilizado)
- **Containerización**: Docker con optimización de build multi-etapa
- **Entrada**: Archivo de texto con una URL por línea
- **Salida**: Pares de URLs acortadas en formato CSV

## Prerrequisitos

### Ejecución Local
- Python 3.11 o superior
- Gestor de paquetes pip
- Conectividad a internet para llamadas API

### Ejecución con Docker
- Docker Engine 20.10+
- Docker Compose (opcional)

## Instalación

### Configuración Local

```bash
# Clonar o descargar los archivos del proyecto
cd /ruta/al/proyecto

# Instalar dependencias
pip install -r requirements.txt
```

### Configuración con Docker

```bash
# Construir la imagen del contenedor
docker build -t url-shortener:latest .

# Verificar creación de imagen
docker images | grep url-shortener
```

## Uso

### Ejecución Local

```bash
# Ejecutar con archivo urls.txt por defecto
python shorten_urls.py

# Ejecutar con archivo de entrada personalizado
python shorten_urls.py < custom_urls.txt
```

### Ejecución con Docker

```bash
# Ejecutar contenedor con urls.txt embebido
docker run --rm url-shortener:latest

# Ejecutar con archivo de URLs externo (montaje de volumen)
docker run --rm -v $(pwd):/app -w /app url-shortener:latest python shorten_urls.py

# Ejecutar con archivo de entrada personalizado
docker run --rm -v $(pwd):/app -w /app url-shortener:latest python -c "
import sys
sys.path.append('/app')
exec(open('/app/shorten_urls.py').read().replace('urls.txt', 'custom_urls.txt'))
"
```

## Formato de Entrada

El servicio espera un archivo de texto (`urls.txt` por defecto) con las siguientes especificaciones:

- Una URL por línea
- Las líneas vacías se ignoran
- Las URLs duplicadas se deduplican automáticamente
- Las URLs sin protocolo se prefijan automáticamente con `https://`

### Ejemplo urls.txt

```
https://www.rei.com/c/mountain-bike-helmets
https://www.rei.com/b/arcteryx/c/mens-insulated-jackets?ir=brand%3Aarcteryx%3Bcategory%3Amens-clothing&r=b%3Bcategory%3Amens-clothing%7Cmens-jackets%7Cmens-insulated-jackets
https://www.rei.com/events/a/camping-and-hiking?course.type.name=OUTDOOR_SCHOOL_CLASS%3Bt_ex&course.type.name=OUTREACH_CLASS%3Bt_ex&course.activityLevel.name=RELAXED%3Bt_ex
```

## Formato de Salida

El servicio genera resultados en stdout en el siguiente formato:

```
https://is.gd/tLsS5u, https://www.rei.com/c/mountain-bike-helmets
https://is.gd/0mPVgH, https://www.rei.com/b/arcteryx/c/mens-insulated-jackets?ir=brand%3Aarcteryx%3Bcategory%3Amens-clothing&r=b%3Bcategory%3Amens-clothing%7Cmens-jackets%7Cmens-insulated-jackets
https://is.gd/f6WYnW, https://www.rei.com/events/a/camping-and-hiking?course.type.name=OUTDOOR_SCHOOL_CLASS%3Bt_ex&course.type.name=OUTREACH_CLASS%3Bt_ex&course.activityLevel.name=RELAXED%3Bt_ex
```

Cada línea contiene:
- URL acortada de la API de is.gd
- URL original
- Separador de coma y espacio

## Manejo de Errores

El servicio implementa manejo integral de errores:

- **Timeouts de red**: Timeout de 10 segundos para solicitudes API
- **URLs inválidas**: Adición automática de protocolo y validación
- **Fallos de API**: Degradación elegante con reporte de errores
- **Errores de E/S de archivos**: Mensajes de error detallados para archivos faltantes
- **Procesamiento de duplicados**: Deduplicación automática con estadísticas

Los mensajes de error se dirigen a stderr, asegurando salida limpia en stdout para procesamiento de pipeline.

## Características de Rendimiento

- **Procesamiento concurrente**: Llamadas API secuenciales para respetar límites de velocidad
- **Eficiencia de memoria**: Procesamiento de flujo de archivos de entrada
- **Protección de timeout**: Previene colgadas en endpoints API no responsivos
- **Deduplicación**: Complejidad O(n) para unicidad de URLs

## Especificaciones del Contenedor

### Imagen Base
- `python:3.11-slim` para superficie de ataque mínima
- Build multi-etapa para tamaño de imagen optimizado

### Consideraciones de Seguridad
- Ejecución de usuario no-root
- Instalación mínima de paquetes
- Sin paquetes del sistema innecesarios

### Requisitos de Recursos
- **Memoria**: 128MB mínimo
- **CPU**: Un solo núcleo suficiente
- **Almacenamiento**: 200MB para imagen de contenedor

## Monitoreo y Logging

El servicio proporciona visibilidad operacional a través de:

- **Reporte de progreso**: Estadísticas de procesamiento de URLs
- **Logging de errores**: Información detallada de fallos a stderr
- **Métricas de éxito**: Conteo de URLs acortadas exitosamente
- **Datos de rendimiento**: Tiempo de procesamiento y throughput

## Ejemplos de Integración

### Integración con Pipeline CI/CD

```yaml
# Ejemplo de GitHub Actions
- name: Acortar URLs
  run: |
    docker run --rm -v ${{ github.workspace }}:/app -w /app url-shortener:latest
```

### Procesamiento por Lotes

```bash
# Procesar múltiples archivos de URLs
for file in urls_*.txt; do
  echo "Procesando $file"
  docker run --rm -v $(pwd):/app -w /app url-shortener:latest python -c "
  import sys
  sys.path.append('/app')
  exec(open('/app/shorten_urls.py').read().replace('urls.txt', '$file'))
  "
done
```

## Solución de Problemas

### Problemas Comunes

1. **Fallos de build de Docker**
   ```bash
   # Verificar estado del daemon Docker
   docker info
   
   # Reconstruir con salida verbose
   docker build --no-cache -t url-shortener:latest .
   ```

2. **Limitación de velocidad de API**
   - El servicio implementa procesamiento secuencial para evitar límites de velocidad
   - Considerar implementar delays para lotes grandes de URLs

3. **Conectividad de red**
   ```bash
   # Probar conectividad API
   curl "https://is.gd/create.php?format=simple&url=https://www.google.com"
   ```

### Modo Debug

```bash
# Ejecutar con salida verbose de Python
docker run --rm -v $(pwd):/app -w /app url-shortener:latest python -v shorten_urls.py
```

## Mantenimiento

### Actualizaciones Regulares
- Monitorear cambios en la API de is.gd
- Actualizar imagen base de Python trimestralmente
- Revisar y actualizar dependencias mensualmente

### Monitoreo
- Implementar health checks para orquestación de contenedores
- Monitorear tiempos de respuesta API y tasas de éxito
- Rastrear throughput de procesamiento y tasas de error

## Licencia

Este proyecto se proporciona tal como está para propósitos educativos y de desarrollo. Asegurar cumplimiento con los términos de servicio de la API de is.gd para uso en producción.

