# 📊 Restaurant Sales & Stock Automator

Este proyecto es una herramienta de **Business Intelligence (BI)** y automatización diseñada para optimizar la gestión operativa de un restaurante. Transforma datos crudos de ventas en reportes ejecutivos profesionales, detectando automáticamente problemas de inventario.

## 🚀 Valor de Negocio
A diferencia de un simple conversor, este sistema actúa como un consultor automático:
* **Análisis de Rotación:** Identifica el "Producto Estrella" del día.
* **Gestión de Stock Crítico:** Emite alertas visuales cuando un producto tiene baja rotación pero un stock alto, permitiendo tomar decisiones inmediatas de marketing o cocina.
* **Automatización de Reportes:** Elimina el trabajo manual de contabilidad al generar y enviar reportes PDF listos para la gerencia.

## 🛠️ Características Técnicas
* **Seguridad Profesional:** Uso de variables de entorno (`.env`) para proteger credenciales SMTP.
* **Validación Robusta:** Sistema de control de errores que verifica la integridad del CSV antes de procesar.
* **Soporte UTF-8:** Generación de PDF con soporte completo para tildes y caracteres especiales mediante `fpdf2`.
* **Logging:** Registro detallado de eventos (INFO, WARNING, ERROR) para un mantenimiento sencillo.
* **Modularidad:** Uso de `pathlib` para asegurar que el script funcione en Windows, Mac o Linux sin cambios.

## 📈 Reporte de Ventas (Resultado Final)
> **Nota:** Debido a cómo GitHub previsualiza archivos binarios, es posible que veas un error de "Unable to render". 
> **Para ver el reporte:** Haz clic en el enlace de abajo y luego usa el botón **Download** de la esquina superior derecha.

* [📄 Ver/Descargar reporte_final.pdf](./reporte_final.pdf)

[![Vista Previa del Reporte](preview_reporte.png)](./reporte_final.pdf)
## 📦 Instalación y Configuración

1. **Clonar el repositorio:**
   ```bash
   git clone [https://github.com/emidiofaisca/Email-report-automator.git](https://github.com/emidiofaisca/Email-report-automator.git)