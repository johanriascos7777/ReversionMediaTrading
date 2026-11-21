const rows: Array<[string, string, string]> = [
  [
    '1m',
    'Arma su propia vela de 1 minuto con los precios que llegan en vivo, y sobre ella una EMA 100.',
    'Es el disparo. La alerta sale cuando el cierre de una vela de 1m cruza su EMA 100 en contra del estiramiento. Se evalúa solo al cerrar el minuto, nunca dentro de la vela.',
  ],
  [
    '5m',
    'EMA 100 y ATR 14 sobre velas de 5m cerradas.',
    'Exige que en los últimos 60 minutos el precio se haya alejado al menos 3 ATR de 5m de la EMA 100 de 5m. También exige al menos 4 pips de recorrido hasta esa EMA, que además es la salida del contrato: objetivo en el 50 % del camino hasta ella, o cierre si la toca.',
  ],
  [
    '15m',
    'EMA 100 sobre velas de 15m cerradas.',
    'Las medias tienen que estar ordenadas en abanico (EMA de 1m, luego la de 5m, luego la de 15m) y el precio tiene que seguir del lado estirado respecto a la de 15m.',
  ],
]

const cell = { padding: '10px 12px', borderBottom: '1px solid rgba(255,255,255,0.06)', verticalAlign: 'top' as const }

export function ConfigActual() {
  return (
    <div style={{ maxWidth: 860, margin: '0 auto', padding: '32px 20px', color: '#d1d5db', fontSize: 14, lineHeight: 1.6 }}>
      <h1 style={{ fontSize: 18, fontWeight: 700, color: '#fff', margin: '0 0 16px' }}>Configuración actual</h1>

      <p>
        La alerta que está encendida hoy (v3 Cascada) usa las tres temporalidades a la vez, cada una con una función.{' '}
        <strong style={{ color: '#fff' }}>El gatillo sale en 1 minuto.</strong>
      </p>

      <p>
        Lo revisé en <code>NestServer/src/cascade/cascadeEngine.ts</code> y <code>market/market.service.ts</code>.
      </p>

      <table style={{ width: '100%', borderCollapse: 'collapse', margin: '16px 0' }}>
        <thead>
          <tr style={{ color: '#9ca3af', textAlign: 'left' }}>
            <th style={cell}>Temporalidad</th>
            <th style={cell}>Qué calcula</th>
            <th style={cell}>Para qué sirve en la alerta</th>
          </tr>
        </thead>
        <tbody>
          {rows.map(([tf, calc, role]) => (
            <tr key={tf}>
              <td style={{ ...cell, color: '#fff', fontWeight: 700 }}>{tf}</td>
              <td style={cell}>{calc}</td>
              <td style={cell}>{role}</td>
            </tr>
          ))}
        </tbody>
      </table>

      <p>
        En resumen: el contexto lo dan las velas de 5m y 15m, y el momento exacto lo da la de 1m. La señal llega como muy
        pronto al cierre del minuto en que se produce el cruce.
      </p>

      <p>
        Un detalle que conviene tener en cuenta: las tres velas (1m, 5m y 15m) se arman aquí con los precios sueltos que
        llegan en vivo, no con velas históricas de 1 minuto de Twelve Data. Eso corresponde al punto pendiente de "velas
        desde 1 minuto".
      </p>

      <p>Esto es lo que dice el código. No miré cómo está configurado el servidor que tienes corriendo ahora.</p>
    </div>
  )
}
