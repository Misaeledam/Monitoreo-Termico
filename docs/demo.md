# Demostración sin hardware

Las sondas SHT31 no se pudieron conseguir para las pruebas (sin stock en el mercado local
y con un costo de importación que no entraba en el presupuesto del prototipo). Por eso la
demostración usa el **entorno virtual simulado**: las sondas se reemplazan por software y
todo lo demás es el mismo código que corre en la Raspberry Pi (análisis, severidad, base
de datos, notificaciones y panel). Sumar las sondas reales queda como trabajo futuro.

El panel lo deja claro con un aviso amarillo: *"Entorno virtual simulado · los datos no
provienen de sondas físicas"*.

## Arrancar

**Windows:** doble clic en `scripts\demo-windows.bat` (necesita Python 3.11 o superior).
La primera vez crea el entorno e instala las dependencias.

**Linux o macOS:** `scripts/demo.sh`

**A mano, con más opciones:**

```bash
python -m monitoreo demo --campana 7                 # semana simulada + demo en vivo
python -m monitoreo demo --acelerar 6                # más lento: un minuto simulado cada 10 s
python -m monitoreo demo --escenario calentamiento   # arrancar en un escenario
python -m monitoreo simular-campana --dias 7 --reemplazar   # solo generar la semana
```

Se abre el navegador en `http://127.0.0.1:8080/`. En la terminal aparece el menú:

```
1. normal          Ambiente normal del bastidor.
2. calentamiento   Falla de refrigeración: la entrada sube 0,5 °C por minuto desde el minuto 5.
3. subida_brusca   Escalón de +8 °C repartido en 5 minutos a partir del minuto 20 (RN-06).
4. sobre_limite    Temperatura de entrada por encima del límite permitido (32 °C).
5. bajo_2          Temperatura de entrada por debajo de 2 °C (punto crítico inferior, RN-03).
6. condensacion    La humedad sube hasta acercar el punto de rocío a la temperatura de entrada.
7. agua            Ambiente normal y detección de agua a partir del minuto 3.
8. falla_sonda     La sonda de salida deja de responder a partir del minuto 2.
```

Se escribe el número y Enter. El escenario empieza de cero en ese momento. `q` termina.

## Qué es cada cosa

- **Campaña simulada (`--campana 7`).** Genera una semana de lecturas sintéticas, una por
  minuto (10 080 ciclos), que pasan por el mismo ciclo del monitor. Emula lo que iba a
  dar la campaña de medición del OE3: un ciclo diario con más calor a la tarde, una falla
  del aire acondicionado el segundo día (sube a crítico y se recupera), una jornada húmeda
  el cuarto y una sonda que deja de responder ocho minutos el sexto. No envía mensajes:
  los cambios de nivel quedan en la tabla de eventos. **No son mediciones reales** y no
  reemplazan la línea base del bastidor.
- **Demostración en vivo.** El monitor corre con el tiempo acelerado (por defecto ×12:
  un minuto simulado cada 5 segundos). El panel se actualiza cada 3 segundos en modo
  simulado.
- **Telegram en vivo (opcional).** Con el token del bot en la variable
  `MONITOREO_TELEGRAM_TOKEN` y el chat_id del teléfono:

  ```bash
  set MONITOREO_TELEGRAM_TOKEN=123456:ABC...        # Windows (en Linux: export ...)
  python -m monitoreo demo --campana 7 --telegram-chat 123456789
  ```

  Cada cambio de nivel llega al teléfono. El token nunca se guarda en el repositorio.

## Guion sugerido para la defensa (5 minutos)

1. **Panel con la semana simulada.** Elegir "7 días" en el gráfico: se ve el ciclo
   diario y el pico de la falla del aire acondicionado. Abajo, la tabla de eventos.
2. **Escenario 2, calentamiento.** La entrada sube 0,5 °C por minuto: primero Aviso
   (24 °C), después Advertencia por la tasa de variación (antes de llegar al umbral) y
   al final Crítico (32 °C). Muestra el valor preventivo de la tasa (RN-06).
3. **Escenario 7, agua.** A los 3 minutos simulados pasa a Crítico inmediato, sin
   histéresis (RN-08). Si Telegram está activo, el mensaje llega al teléfono.
4. **Escenario 8, falla de sonda.** El sistema no se cae: marca la lectura inválida y
   avisa (tolerancia a fallos).
5. **Escenario 1, normal.** El sistema vuelve a Normal y la tabla de eventos registra
   la normalización.
6. **Exportar 7 días (CSV)** desde el encabezado del panel.
7. Mostrar en GitHub las pruebas automáticas en verde (pestaña Actions).

## Límites de la demostración

- Los valores salen de funciones conocidas, no de un bastidor. Por eso verifican que el
  sistema calcula, clasifica y avisa bien, pero no caracterizan el bastidor de Aurea Tech.
- Para no validar el sistema solo contra datos programados por el mismo autor, la prueba
  con las sondas reales debe incluir eventos físicos controlados (aire caliente, vapor,
  una gota de agua sobre la sonda), lejos de los equipos.
