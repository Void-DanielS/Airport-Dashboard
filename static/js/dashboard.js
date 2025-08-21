// script.js

document.addEventListener('DOMContentLoaded', () => {
  // --- 1) Inicializar mapa Leaflet ---
  const map = L.map('map').setView([0, 0], 2);
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; OpenStreetMap contributors'
  }).addTo(map);
  const routeLayer = L.layerGroup().addTo(map);

  // --- 2) Referencias a elementos DOM ---
  const dateInput = document.getElementById('datePicker');
  const tbody = document.querySelector('#flights-table tbody');

  // Canvas para Chart.js
  const ctxAirlines    = document.getElementById('chart-airlines').getContext('2d');
  const ctxClasses     = document.getElementById('chart-classes').getContext('2d');
  const ctxBookings    = document.getElementById('chart-bookings').getContext('2d');
  const ctxSeasonality = document.getElementById('chart-seasonality').getContext('2d');
  const ctxDuration    = document.getElementById('chart-duration').getContext('2d');
  const ctxFares       = document.getElementById('chart-fares').getContext('2d');
  const ctxTimeseries  = document.getElementById('chart-timeseries').getContext('2d');
  const ctxHeatmap     = document.getElementById('chart-heatmap').getContext('2d');

  // Chart.js instances
  let chartAirlines, chartClasses, chartBookings, chartSeasonality;
  let chartDuration, chartFares, chartTimeseries, chartHeatmap;

  // --- 3) Al cambiar la fecha, refrescar todo ---
  dateInput.addEventListener('change', () => {
    const date = dateInput.value;
    updateFlightsTable(date);
    updateRoutesOnMap(date);
    updateStatCharts(date);
  });

  // Ejecutar al cargar
  if (dateInput.value) {
    const initialDate = dateInput.value;
    updateFlightsTable(initialDate);
    updateRoutesOnMap(initialDate);
    updateStatCharts(initialDate);
  }

  // ---------------------------------------------------
  // Función: actualizar tabla de vuelos
  // ---------------------------------------------------
  function updateFlightsTable(date) {
    fetch(`/api/flights?date=${encodeURIComponent(date)}`)
      .then(res => res.json())
      .then(data => {
        tbody.innerHTML = '';
        data.forEach(f => {
          const tr = document.createElement('tr');
          tr.innerHTML = `
            <td>${f.departure_time}</td>
            <td>${f.flight_ID}</td>
            <td>${f.destination}</td>
            <td>${f.airline}</td>
            <td>${f.season}</td>
          `;
          tbody.appendChild(tr);
        });
      })
      .catch(console.error);
  }

  // ---------------------------------------------------
  // Función: actualizar rutas en el mapa
  // ---------------------------------------------------
  function updateRoutesOnMap(date) {
    routeLayer.clearLayers();
    fetch(`/api/routes?date=${encodeURIComponent(date)}`)
      .then(res => res.json())
      .then(data => {
        if (!data.length) return;
        const bounds = [];
        data.forEach(f => {
          const src = [ +f.src_lat, +f.src_lon ];
          const dst = [ +f.dst_lat, +f.dst_lon ];
          L.marker(src).bindPopup(`${f.src_name}<br/>Salida: ${f.departure}`)
                       .addTo(routeLayer);
          L.marker(dst).bindPopup(f.dst_name)
                       .addTo(routeLayer);
          L.polyline([src, dst], { color: 'cyan', weight: 2 })
            .addTo(routeLayer);
          bounds.push(src, dst);
        });
        map.fitBounds(bounds, { padding: [50, 50] });
      })
      .catch(console.error);
  }

  // ---------------------------------------------------
  // Función: actualizar todos los gráficos de estadísticas
  // ---------------------------------------------------
  function updateStatCharts(date) {
    updatePieChart('/api/stats/airlines',    chartAirlines,    ctxAirlines,    'Aerolíneas');
    updatePieChart('/api/stats/classes',     chartClasses,     ctxClasses,     'Clases');
    updatePieChart('/api/stats/bookings',    chartBookings,    ctxBookings,    'Booking Source');
    updatePieChart('/api/stats/seasonality', chartSeasonality, ctxSeasonality, 'Estacionalidad');
    updateScatter('/api/stats/duration', chartDuration, ctxDuration);
    updateHistogram('/api/stats/fares',    chartFares,    ctxFares);
    updateLine('/api/stats/timeseries',    chartTimeseries, ctxTimeseries);
    updateHeatmap('/api/stats/heatmap',    chartHeatmap,    ctxHeatmap);
    
    // Helpers
    function updatePieChart(endpoint, chartRef, ctx, label) {
      fetch(`${endpoint}?date=${encodeURIComponent(date)}`)
        .then(res => res.json())
        .then(data => {
          const labels = data.map(r => r.label);
          const values = data.map(r => r.value);
          if (chartRef) chartRef.destroy();
          chartRef = new Chart(ctx, {
            type: 'pie',
            data: { labels, datasets: [{ data: values }] },
            options: { plugins:{ title:{display:true,text:label} } }
          });
        }).catch(console.error);
    }

    function updateScatter(endpoint, chartRef, ctx) {
      fetch(`${endpoint}?date=${encodeURIComponent(date)}`)
        .then(res => res.json())
        .then(data => {
          const points = data.map(r => ({ x: r.days_before, y: r.duration }));
          if (chartRef) chartRef.destroy();
          chartRef = new Chart(ctx, {
            type: 'scatter',
            data: { datasets:[{ label:'Duración vs Anticipación', data: points }] },
            options: {
              scales:{
                x:{ title:{display:true,text:'Días Antes'} },
                y:{ title:{display:true,text:'Duración (hrs)'} }
              },
              plugins:{ legend:{display:false} }
            }
          });
        }).catch(console.error);
    }

    function updateHistogram(endpoint, chartRef, ctx) {
      fetch(`${endpoint}?date=${encodeURIComponent(date)}`)
        .then(res => res.json())
        .then(obj => {
          const counts = obj.counts;
          const bins   = obj.bins.slice(0, counts.length);
          if (chartRef) chartRef.destroy();
          chartRef = new Chart(ctx, {
            type: 'bar',
            data: { labels: bins, datasets:[{ label:'Hist. Tarifas', data:counts }] },
            options:{ scales:{ x:{ title:{display:true,text:'Tarifa'} },
                               y:{ title:{display:true,text:'Frecuencia'} } } }
          });
        }).catch(console.error);
    }

    function updateLine(endpoint, chartRef, ctx) {
      fetch(endpoint)
        .then(res => res.json())
        .then(obj => {
          if (chartRef) chartRef.destroy();
          chartRef = new Chart(ctx, {
            type: 'line',
            data: { labels: obj.labels, datasets:[{ label:'Vuelos', data:obj.values, fill:true }] },
            options:{ scales:{ x:{ title:{display:true,text:'Fecha'} },
                               y:{ title:{display:true,text:'Cantidad'} } } }
          });
        }).catch(console.error);
    }

    function updateHeatmap(endpoint, chartRef, ctx) {
      fetch(endpoint)
        .then(res => res.json())
        .then(obj => {
          // Usamos una librería simple: lo pintamos como imagen de canvas
          const weekdays = obj.rows;
          const hours    = obj.cols;
          const data     = obj.data;
          const cellW = ctx.canvas.width / hours.length;
          const cellH = ctx.canvas.height / weekdays.length;
          const c = ctx; 
          c.clearRect(0,0,ctx.canvas.width,ctx.canvas.height);
          // escala de color
          const max = Math.max(...data.flat());
          data.forEach((row,i) => {
            row.forEach((val,j) => {
              const intensity = val / max;
              c.fillStyle = `rgba(0,150,255,${intensity})`;
              c.fillRect(j*cellW, i*cellH, cellW, cellH);
            });
          });
          // ejes y labels (omito por brevedad)
        }).catch(console.error);
    }
  }
});
