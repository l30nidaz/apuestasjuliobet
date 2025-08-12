# JulioBet - Gestor de Apuestas Deportivas 🎯

Sistema completo para gestionar y analizar tus apuestas deportivas con estadísticas avanzadas, calculadoras y dashboard interactivo.

## 📋 Características Principales

- **Dashboard interactivo** con estadísticas en tiempo real
- **Gestión completa de apuestas** (CRUD con filtros avanzados)
- **Calculadoras especializadas** (simple, combinadas, sistema, value bet)
- **Análisis estadístico avanzado** con gráficos y métricas
- **Gestión de bankroll** con recomendaciones
- **Convertidor de cuotas** (decimal, fraccionaria, americana)
- **Diseño responsivo** moderno y elegante
- **Exportación de reportes** en múltiples formatos

## 🛠 Tecnologías Utilizadas

- **Backend**: Flask (Python)
- **Base de datos**: MongoDB
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Gráficos**: Chart.js
- **Iconos**: Font Awesome 6

## 📦 Instalación

### Prerrequisitos

1. **Python 3.8+** instalado en tu sistema
2. **MongoDB** instalado y ejecutándose
3. **Git** (opcional, para clonar el repositorio)

### Paso 1: Configurar el entorno

```bash
# Crear directorio del proyecto
mkdir juliobet-system
cd juliobet-system

# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
# En Windows:
venv\Scripts\activate
# En Linux/Mac:
source venv/bin/activate
```

### Paso 2: Instalar dependencias

```bash
pip install -r requirements.txt
```

### Paso 3: Configurar MongoDB

1. **Asegúrate de que MongoDB esté ejecutándose**:
   ```bash
   # Verificar si MongoDB está corriendo
   mongosh --eval "db.runCommand({ping: 1})"
   ```

2. **La aplicación creará automáticamente la base de datos `juliobet_db`**

### Paso 4: Estructura de archivos

Organiza los archivos de la siguiente manera:

```
juliobet-system/
│
├── app.py                 # Aplicación principal
├── requirements.txt       # Dependencias
├── README.md             # Este archivo
│
└── templates/            # Templates HTML
    ├── base.html
    ├── dashboard.html
    ├── apuestas.html
    ├── nueva_apuesta.html
    ├── editar_apuesta.html
    ├── estadisticas.html
    └── calculadora.html
```

### Paso 5: Ejecutar la aplicación

```bash
# Asegúrate de estar en el directorio del proyecto con el entorno virtual activado
python app.py
```

La aplicación estará disponible en: `http://localhost:5000`

## 🚀 Uso de la Aplicación

### Dashboard Principal
- **Vista general** de tus estadísticas
- **Gráficos interactivos** de rendimiento
- **Métricas clave**: ROI, porcentaje de acierto, balance
- **Apuestas recientes** con acceso rápido

### Gestión de Apuestas
- **Lista completa** con filtros por fecha, casa, deporte, resultado
- **Vista de tabla o cards** para mejor visualización
- **Exportación a CSV** para análisis externos
- **Búsqueda avanzada** con múltiples criterios

### Calculadoras
- **Simple**: Cuota × Monto = Ganancia
- **Combinadas**: Múltiples selecciones con cuota total
- **Sistema**: Apuestas parciales con combinaciones
- **Value Bet**: Detecta apuestas con valor positivo
- **Gestión de Bankroll**: Recomendaciones de monto

### Estadísticas Avanzadas
- **Evolución mensual** de ganancias y ROI
- **Análisis por deporte** y casa de apuestas
- **Distribución de resultados** con gráficos
- **Rachas ganadoras y perdedoras**
- **Reportes exportables** en PDF, Excel, CSV

## ⚙️ Configuración Avanzada

### Variables de Entorno

Crea un archivo `.env` para configuraciones personalizadas:

```env
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=tu_clave_secreta_super_segura
MONGO_URI=mongodb://localhost:27017/juliobet_db
```

### Configuración de Producción

Para desplegar en producción:

1. **Usar un servidor WSGI** como Gunicorn:
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

2. **Configurar MongoDB Atlas** para base de datos en la nube

3. **Usar nginx** como proxy reverso (recomendado)

## 📊 Estructura de Datos

### Colección `apuestas`
```json
{
  "_id": "ObjectId",
  "casa_apuestas": "Bet365",
  "fecha": "2024-08-07",
  "deporte": "Fútbol",
  "evento": "Real Madrid vs Barcelona",
  "tipo_apuesta": "Ganador",
  "seleccion": "Real Madrid gana",
  "cuota": 1.85,
  "monto": 100.00,
  "ganancia_potencial": 85.00,
  "resultado": "pendiente", // ganada, perdida, pendiente
  "ganancia": 0.00,
  "notas": "Comentarios adicionales",
  "fecha_creacion": "2024-08-07T10:30:00",
  "fecha_actualizacion": "2024-08-07T10:30:00"
}
```

## 🔧 Personalización

### Agregar Nuevas Casas de Apuestas

Edita los arrays en `nueva_apuesta.html` y `editar_apuesta.html`:

```html
<option value="TuCasaNueva">Tu Casa Nueva</option>
```

### Modificar Deportes Disponibles

Actualiza la lista en los templates de formularios:

```html
<option value="TuDeporte">🏆 Tu Deporte</option>
```

### Cambiar Colores y Estilos

Modifica las variables CSS en `base.html`:

```css
:root {
    --primary-color: #tu-color-primario;
    --success-color: #tu-color-exito;
    /* ... más colores */
}
```

## 🐛 Solución de Problemas

### Error de conexión a MongoDB
```bash
# Verificar que MongoDB esté corriendo
sudo systemctl start mongod  # Linux
brew services start mongodb  # Mac
# Windows: Iniciar desde Services o MongoDB Compass
```

### Error de módulos no encontrados
```bash
# Reinstalar dependencias
pip install -r requirements.txt --force-reinstall
```

### Puerto 5000 ocupado
```bash
# Cambiar puerto en app.py
if __name__ == '__main__':
    app.run(debug=True, port=5001)
```

## 📈 Próximas Características

- [ ] **Autenticación de usuarios** con roles
- [ ] **API REST completa** para integración
- [ ] **Notificaciones push** para recordatorios
- [ ] **Análisis predictivo** con machine learning
- [ ] **Integración con APIs** de casas de apuestas
- [ ] **Modo oscuro** y temas personalizables
- [ ] **App móvil** con React Native

## 🤝 Contribución

Si quieres contribuir al proyecto:

1. Fork el repositorio
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Puedes usarlo, modificarlo y distribuirlo libremente.

## 👨‍💻 Autor

Desarrollado con ❤️ por el equipo JulioBet

## 📞 Soporte

Si tienes algún problema o sugerencia:

- **Issues**: Abre un issue en GitHub
- **Email**: soporte@juliobet.com
- **Discord**: JulioBet Community

---

⭐ **¡Si te gusta el proyecto, no olvides darle una estrella!** ⭐