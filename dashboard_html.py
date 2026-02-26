import pandas as pd
import os

# 匯入 csv
BASE_DIR = os.path.dirname(__file__)
csv_path = os.path.join(BASE_DIR, "data", "Cleaned_Mobile_Dataset_for_Consumer_Chart.csv")
df = pd.read_csv(csv_path)
data_json = df.to_json(orient="records")

html_ = f"""
  <!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>📱 Mobile Comparison Dashboard</title>
  <script src="https://d3js.org/d3.v7.min.js"></script>
  <style>
  /* --- Reset & base --- */
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    background: linear-gradient(135deg, #00a497 0%, #c1c1c1 100%);
    min-height: 100vh;
    color: #333;
    user-select: none;
  }}
  .container {{ max-width: 1400px; margin: 0 auto; padding: 20px; }}
  .header {{ text-align: center; margin-bottom: 30px; color: white; }}
  .header h1 {{ font-size: 2.5rem; font-weight: 700; margin-bottom: 10px; text-shadow: 2px 2px 4px rgba(0,0,0,0.3); }}
  .header p {{ font-size: 1.1rem; opacity: 0.9; }}
  .dashboard {{
    background: rgba(255,255,255,0.95);
    backdrop-filter: blur(10px);
    border-radius: 20px; padding: 30px;
    box-shadow: 0 20px 40px rgba(0,0,0,0.1);
    border: 1px solid rgba(255,255,255,0.2);
    position: relative;
  }}
  .controls {{
    display: grid; grid-template-columns: repeat(auto-fit,minmax(250px,1fr));
    gap: 20px; margin-bottom: 30px; padding: 20px;
    background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    border-radius: 15px; box-shadow: inset 0 2px 4px rgba(0,0,0,0.1);
  }}
  .control-group {{ display:flex; flex-direction:column; gap:8px; }}
  .control-group label {{ font-weight:600; color:#4a5568; font-size:.9rem; text-transform:uppercase; letter-spacing:.5px; }}
  .brand-filters {{ display:flex; flex-wrap:wrap; gap:10px; margin-top:10px; }}
  .brand-filter {{ user-select:none; }}
  .brand-filter input {{ display:none; }}
  .brand-filter label {{
    padding:8px 16px; background:#fff; border:2px solid #e2e8f0;
    border-radius:25px; cursor:pointer; transition:.3s; font-size:.85rem; font-weight:500;
  }}
  .brand-filter input:checked + label {{
    background: linear-gradient(135deg,#00a497 0%,#c1c1c1 100%);
    color:#fff; border-color:#00a497;
    transform: translateY(-2px);
    box-shadow:0 4px 8px rgba(102,126,234,0.3);
  }}
  .price-select {{ padding:10px 14px; border:2px solid #e2e8f0; border-radius:10px; background:#fff; font-size:1rem; cursor:pointer; width:fit-content; transition:border-color .3s; }}
  .price-select:focus {{ outline:none; border-color:#00a497; box-shadow:0 0 0 3px rgba(102,126,234,0.1); }}
  .chart-container {{ background:#fff; border-radius:15px; padding:20px; box-shadow:0 10px 30px rgba(0,0,0,0.1); margin-bottom:40px; position:relative; overflow:visible; }}
  svg {{ background: linear-gradient(135deg,#f8fafc 0%,#f1f5f9 100%); border-radius:10px; overflow:visible; }}
  .axis-label {{ font-size:14px; font-weight:600; fill:#4a5568; }}
  .tooltip {{ position:absolute; background:rgba(0,0,0,0.9); color:#fff; padding:15px; border-radius:10px; pointer-events:none; font-size:13px; box-shadow:0 10px 25px rgba(0,0,0,0.2); backdrop-filter:blur(10px); border:1px solid rgba(255,255,255,0.1); max-width:280px; transition:opacity .3s; z-index:10; }}
  .tooltip strong {{ color:#fbbf24; font-size:14px; }}
  .legend {{ position:absolute; top:50px; right:40px; width:110px; background:rgba(255,255,255,0.9); padding:15px; border-radius:10px; border:1px solid #e2e8f0; box-shadow:0 5px 15px rgba(0,0,0,0.1); }}
  .legend div {{ display:flex; align-items:center; margin-bottom:20px; }}
  .legend rect {{ fill:none; stroke:#444; }}
  .legend span {{ margin-left:10px; font-size:13px; color:#444; }}
  .mobile-icon {{ filter:drop-shadow(2px 2px 4px rgba(0,0,0,0.2)); cursor: pointer; transition: all .3s ease; }}
  .mobile-icon:hover {{ filter:drop-shadow(4px 4px 8px rgba(0,0,0,0.4)); transform: scale(1.05); }}
  .mobile-icon.selected {{ stroke: #fbbf24; stroke-width: 3px; }}
  /* Table for comparison */
  #comparisonTable {{ border-collapse: collapse; width: 100%; margin-left: 20px; }}
  #comparisonTable th, #comparisonTable td {{ border: 1px solid #ddd; padding: 8px; text-align: left; font-size: 13px; }}
  #comparisonTable th {{ background: #f1f5f9; }}

  /* Parallel Coordinates specific styles */
  .parallel-axis .domain {{ display: none; }} /* Hide axis domain line */
  .parallel-axis .tick line {{ stroke: #ccc; }}
  .parallel-axis .tick text {{ fill: #555; font-size: 10px; }}
  .parallel-line {{ stroke-opacity: 0.7; transition: stroke-opacity 0.2s, stroke-width 0.2s; }}
  .parallel-line:hover {{ stroke-opacity: 1; stroke-width: 3px !important; }} /* Ensure hover stroke-width overrides */

  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <h1>📱 Mobile Comparison Dashboard</h1>
      <p>Explore and compare mobile phones by weight, battery capacity, and RAM</p>
    </div>
    <div class="dashboard">
      <div class="controls">
        <div class="control-group">
          <label>🏢 Select Brands</label>
          <div id="brandFilters" class="brand-filters"></div>
        </div>
        <div class="control-group">
          <label for="priceRangeSelect">💰 Price Range (USD)</label>
          <select id="priceRangeSelect" class="price-select">
            <option value="0-400">💸 Budget: 0–400</option>
            <option value="401-800">💳 Mid: 401–800</option>
            <option value="801-1000">💎 Premium: 801–1000</option>
            <option value="1001-1200" selected>🏆 Flagship: 1001–1200</option>
            <option value="1201-100000">👑 Ultra: 1201+</option>
          </select>
        </div>
      </div>

      <div class="chart-container" id="bubbleContainer">
        <div id="loading" class="loading">Loading mobile data...</div>
        <svg width="1200" height="600" style="display:none">
          <defs><clipPath id="chartClip"><rect width="1000" height="520"></rect></clipPath></defs>
        </svg>
        <div id="legend" class="legend"></div>
      </div>

      <div class="chart-container" style="display:flex; align-items:flex-start;">
        <div style="flex:0 0 400px;">
          <h3>Radar Comparison</h3>
          <svg id="radarChart" width="400" height="400"></svg>
        </div>
        <div style="flex:1;">
          <h3>Selected Devices</h3>
          <table id="comparisonTable">
            <thead>
              <tr>
                <th>Model</th>
                <th>Weight (g)</th>
                <th>RAM (GB)</th>
                <th>Battery (mAh)</th>
                <th>Screen (in)</th>
                <th>Price (USD)</th>
              </tr>
            </thead>
            <tbody></tbody>
          </table>
        </div>
      </div>

      <div class="chart-container">
        <h3>Parallel Coordinates</h3>
        <svg id="parallelChart" width="1200" height="500"></svg> </div>
    </div>
  </div>

  <script>
  (async () => {{
    const data = {data_json};
    const selectedModels = new Set();

    // UI Setup
    const brands = Array.from(new Set(data.map(d => d.Company))).sort();
    const brandDiv = d3.select('#brandFilters');
    brands.forEach((b, i) => {{
      const f = brandDiv.append('div').attr('class', 'brand-filter');
      f.append('input')
        .attr('type', 'checkbox')
        .attr('id', `b${{i}}`)
        .attr('value', b)
        .property('checked', true);
      f.append('label')
        .attr('for', `b${{i}}`)
        .text(b);
    }});
    const priceSelect = d3.select('#priceRangeSelect');

    // Bubble Chart Setup
    const svg = d3.select('#bubbleContainer svg'),
          margin = {{top:30, right:150, bottom:60, left:80}},
          width  = +svg.attr('width')  - margin.left - margin.right,
          height = +svg.attr('height') - margin.top  - margin.bottom;

    const chart = svg.append('g')
      .attr('transform', `translate(${{margin.left}},${{margin.top}})`)
      .attr('clip-path', 'url(#chartClip)');

    const xScale = d3.scaleLinear().range([0, width]),
          yScale = d3.scaleLinear().range([height, 0]),
          rScale = d3.scaleSqrt().range([15, 40]);

    const xAxisG = svg.append('g')
          .attr('transform', `translate(${{margin.left}},${{margin.top + height}})`);
    const yAxisG = svg.append('g')
          .attr('transform', `translate(${{margin.left}},${{margin.top}})`);

    svg.append('text')
        .attr('class','axis-label')
        .attr('x', margin.left + width/2)
        .attr('y', margin.top + height + 45)
        .style('text-anchor','middle')
        .text('⚖️ Weight (g)');

    svg.append('text')
        .attr('class','axis-label')
        .attr('transform', `translate(${{margin.left-50}},${{margin.top + height/2}}) rotate(-90)`)
        .style('text-anchor', 'middle') // Corrected 'text-ank' to 'text-anchor'
        .text('🔋 Battery (mAh)');

    xScale.domain(d3.extent(data, d => d.Weight_g)).nice();
    yScale.domain(d3.extent(data, d => d.Battery_mAh)).nice();
    rScale.domain(d3.extent(data, d => d.RAM_GB));

    xAxisG.call(d3.axisBottom(xScale));
    yAxisG.call(d3.axisLeft(yScale));

    const legend = d3.select('#legend')
      .html('<strong>RAM (GB)</strong><br><br>');
    const ramExt = d3.extent(data, d => d.RAM_GB);
    [ramExt[0], d3.mean(ramExt), ramExt[1]].forEach(v => {{
      const size = 2 * rScale(v);
      const g = legend.append('div').style('display','flex').style('align-items','center');
      g.append('svg')
        .attr('width', size)
        .attr('height', size)
        .append('rect')
          .attr('width', size)
          .attr('height', size)
          .attr('fill','none')
          .attr('stroke','#444');
      g.append('span').text(v.toFixed(1) + ' GB');
    }});

    const zoom = d3.zoom()
      .scaleExtent([0.5, 5])
      .translateExtent([[0,0],[+svg.attr('width'), +svg.attr('height')]])
      .on('zoom', ev => {{
        const t  = ev.transform;
        const zx = t.rescaleX(xScale);
        const zy = t.rescaleY(yScale);
        chart.selectAll('image')
          .attr('x', d => zx(d.Weight_g) - rScale(d.RAM_GB))
          .attr('y', d => zy(d.Battery_mAh) - rScale(d.RAM_GB));
        xAxisG.call(d3.axisBottom(zx));
        yAxisG.call(d3.axisLeft(zy));
      }});
    svg.call(zoom);

    const drag = d3.drag()
      .on('start', (ev) => {{
        ev.subject._x0 = +d3.select(ev.sourceEvent.target).attr('x');
        ev.subject._y0 = +d3.select(ev.sourceEvent.target).attr('y');
      }})
      .on('drag', ev => {{
        d3.select(ev.sourceEvent.target)
          .attr('x', ev.x - rScale(ev.subject.RAM_GB))
          .attr('y', ev.y - rScale(ev.subject.Battery_mAh));
      }})
      .on('end', (ev) => {{
        d3.select(ev.sourceEvent.target)
          .transition().duration(750)
          .attr('x', ev.subject._x0)
          .attr('y', ev.subject._y0);
      }});

    const tooltip = d3.select('body').append('div').attr('class','tooltip').style('opacity',0); // Init with opacity 0

    const brush = d3.brush()
      .extent([[0,0],[width, height]])
      .on('end', ({{selection}}) => {{
        if (!selection) return;
        const [[x0,y0],[x1,y1]] = selection;
        const currentXScale = d3.zoomTransform(svg.node()).rescaleX(xScale); // Use transformed scale for brushing
        const currentYScale = d3.zoomTransform(svg.node()).rescaleY(yScale);

        selectedModels.clear();
        chart.selectAll('image').each(function(d) {{
          const cx = currentXScale(d.Weight_g), // Use current scales
                cy = currentYScale(d.Battery_mAh),
                sel = cx>=x0 && cx<=x1 && cy>=y0 && cy<=y1;
          d3.select(this).classed('selected', sel);
          if (sel) selectedModels.add(d.Model);
        }});
        updateDetails();
        chart.select('.brush').call(brush.move, null);
      }});
    chart.append('g').attr('class','brush').call(brush);

    // Radar Setup
    const rSvg = d3.select('#radarChart'),
          rM   = {{top:40,right:40,bottom:40,left:40}},
          rW   = +rSvg.attr('width')  - rM.left - rM.right,
          rH   = +rSvg.attr('height') - rM.top  - rM.bottom,
          R    = Math.min(rW, rH)/2,
          rG   = rSvg.append('g')
                     .attr('transform', `translate(${{rM.left + rW/2}},${{rM.top + rH/2}})`);

    const radarVars   = ['Weight_g','Battery_mAh','Price_USD','RAM_GB'],
          slice       = 2*Math.PI/radarVars.length,
          radarColor  = d3.scaleOrdinal().domain(brands).range(d3.schemeCategory10),
          radialScale = {{}};
    radarVars.forEach(v => {{
      radialScale[v] = d3.scaleLinear()
        .domain(d3.extent(data, d => +d[v]||0)) // Radar might also benefit from robust domain like parallel
        .range([0, R]);
    }});
    for (let lvl=1; lvl<=4; lvl++) {{
      rG.append('circle')
        .attr('r', R*lvl/4)
        .attr('fill','none')
        .attr('stroke','#CDCDCD')
        .attr('stroke-dasharray','2,2');
    }}
    radarVars.forEach((v,i) => {{
      const angle = Math.PI/2 - i*slice, // starts at top and goes clockwise
            x2    = Math.cos(angle)*R,
            y2    = -Math.sin(angle)*R; // SVG Y is downwards
      rG.append('line')
        .attr('x1',0).attr('y1',0)
        .attr('x2',x2).attr('y2',y2)
        .attr('stroke','#888');
      const lx = (R+15)*Math.cos(angle),
            ly = -(R+15)*Math.sin(angle); // SVG Y is downwards
      
      let ta='middle';
      // Text anchor adjustments based on angle for better readability
      if (angle > Math.PI*0.05 && angle < Math.PI*0.95) ta = 'start'; // Right side
      else if (angle < -Math.PI*0.05 && angle > -Math.PI*0.95) ta = 'end';   // Left side
      
      rG.append('text')
        .attr('x', lx)
        .attr('y', ly)
        .attr('text-anchor', ta)
        .attr('alignment-baseline', 'middle')
        .attr('font-size','11px')
        .text(v.replace('_',' '));
    }});

    // Parallel Coordinates Setup
    const pSvg = d3.select('#parallelChart'); // Width/Height set in HTML/CSS or here
    const pM = {{top: 40, right: 50, bottom: 40, left: 50 }}, // Adjusted margins slightly
          pW = +pSvg.attr('width')  - pM.left - pM.right,
          pH = +pSvg.attr('height') - pM.top  - pM.bottom,
          pG = pSvg.append('g')
                 .attr('transform', `translate(${{pM.left}},${{pM.top}})`);

    const dims = ['Weight_g','RAM_GB','FrontCamera','BackCamera','Battery_mAh','Screen','Price_USD','Launched_Year'];

    const xPar = d3.scalePoint()
      .domain(dims)
      .range([0, pW])
      .padding(0.2); // Small padding so axes aren't at the very edge

    const yPar = {{}}; // This will be populated by the modified logic

    // Helper function to parse numeric value, returns undefined if not valid for extent/scale
    function getNumericValue(value) {{
        if (value === null || value === undefined || String(value).trim() === "") {{
            return undefined;
        }}
        const num = parseFloat(String(value).replace(/,/g, '')); // Remove commas for parsing
        return isNaN(num) ? undefined : num;
    }}

    dims.forEach(dim => {{
      let domainValues = data.map(d => getNumericValue(d[dim])).filter(v => v !== undefined);
      let currentDomain;

      if (domainValues.length === 0) {{
        // Fallback domain if no valid data points
        if (dim === 'Launched_Year') currentDomain = [new Date().getFullYear() - 5, new Date().getFullYear()];
        else if (dim === 'Price_USD') currentDomain = [0, 1000];
        else if (dim === 'Battery_mAh') currentDomain = [0, 5000];
        else if (dim === 'Weight_g') currentDomain = [0, 300];
        else if (dim === 'RAM_GB' || dim === 'FrontCamera' || dim === 'BackCamera' || dim === 'Screen') currentDomain = [0,16];
        else currentDomain = [0, 1]; // Generic fallback
      }} else {{
        currentDomain = d3.extent(domainValues);
      }}

      // Handle cases where min and max are the same
      if (currentDomain[0] === currentDomain[1]) {{
        const val = currentDomain[0];
        let delta = Math.abs(val * 0.1) || 0.5; // 10% delta or 0.5 if val is 0
        currentDomain = [val - delta, val + delta];
        
        // Ensure non-negative domains for relevant features
        if ((dim === 'Weight_g' || dim === 'RAM_GB' || dim === 'FrontCamera' || dim === 'BackCamera' || dim === 'Battery_mAh' || dim === 'Screen' || dim === 'Price_USD') && currentDomain[0] < 0) {{
            currentDomain[0] = 0;
            if (currentDomain[1] <= 0) currentDomain[1] = Math.max(val + delta, 1); // Ensure range and positive if original val was 0
        }}
         if (dim === 'Launched_Year' && (val < 1900 || currentDomain[0] < 1900)) {{ // Sanity for year
            currentDomain = [Math.max(1900, val -1), val + 1];
        }}
      }}
      
      yPar[dim] = d3.scaleLinear()
        .domain(currentDomain)
        .range([pH, 0])
        .nice(); // .nice() adjusts the domain to "nice" round numbers
    }});


    // update function
    function update() {{
      selectedModels.clear();
      chart.selectAll('.mobile-icon.selected').classed('selected', false);
      updateDetails();

      const selBrands = Array.from(d3.selectAll('#brandFilters input:checked').nodes(), n => n.value);
      const [pMin,pMax] = priceSelect.property('value').split('-').map(Number);
      const filt = data.filter(d => selBrands.includes(d.Company) && d.Price_USD>=pMin && d.Price_USD<=pMax);
      const imgs = chart.selectAll('image.mobile-icon').data(filt, d => d.Model); // Added class to selection

      function name_to_link(company_name) {{
        if (company_name == "Samsung") return "https://res.cloudinary.com/dhsdm3qos/image/upload/v1748414778/dataVizCourse/Samsung_k8dzb1.png"
        else if (company_name == "Apple") return "https://res.cloudinary.com/dhsdm3qos/image/upload/v1748414778/dataVizCourse/Apple_f0jmvy.png"
        else if (company_name == "Vivo") return "https://res.cloudinary.com/dhsdm3qos/image/upload/v1748433708/dataVizCourse/Vivo_vnvkcj.png"
        else if (company_name == "Oppo") return "https://res.cloudinary.com/dhsdm3qos/image/upload/v1748433708/dataVizCourse/Oppo_cn1yyz.png"
        else if (company_name == "POCO") return "https://res.cloudinary.com/dhsdm3qos/image/upload/v1748433708/dataVizCourse/Poco_e0linq.png"
        else if (company_name == "Realme") return "https://res.cloudinary.com/dhsdm3qos/image/upload/v1748433708/dataVizCourse/Realme_yv2xke.png"
        else if (company_name == "Sony") return "https://res.cloudinary.com/dhsdm3qos/image/upload/v1748433708/dataVizCourse/Sony_nlkkva.png"
        else if (company_name == "Xiaomi") return "https://res.cloudinary.com/dhsdm3qos/image/upload/v1748414778/dataVizCourse/xiaomi_kexkc1.png"
        else if (company_name == "Google") return "https://res.cloudinary.com/dhsdm3qos/image/upload/v1748433708/dataVizCourse/Google_daufye.png"
        else return "https://res.cloudinary.com/dhsdm3qos/image/upload/v1748433708/dataVizCourse/smartphone_go7gru.png"
      }}

      imgs.join(
        enter => enter.append('image')
          .attr('class','mobile-icon') // Ensure class is set on enter
          .attr('clip-path','url(#chartClip)')
          .attr('href', d => `${{name_to_link(d.Company)}}`) // Make sure these PNGs exist in the same folder
          .attr('width', d => 2*rScale(d.RAM_GB))
          .attr('height', d => 2*rScale(d.RAM_GB))
          .attr('x', d => xScale(d.Weight_g) - rScale(d.RAM_GB))
          .attr('y', d => yScale(d.Battery_mAh) - rScale(d.RAM_GB))
          .style('filter','drop-shadow(2px 2px 4px rgba(0,0,0,0.2))')
          .style('cursor','pointer')
          .call(drag)
          .on('mouseover', (event,d) => {{
            tooltip.transition().duration(200).style('opacity', .9);
            tooltip.html(
              `<strong>${{d.Model}}</strong><br>` +
              `Brand: ${{d.Company}}<br>` +
              `RAM: ${{d.RAM_GB}} GB<br>` +
              `Battery: ${{d.Battery_mAh}} mAh<br>` +
              `US Price: $${{d.Price_USD}}`
            )
            .style('left', event.pageX + 10 + 'px')
            .style('top',  event.pageY - 28 + 'px');
          }})
          .on('mouseout', () => tooltip.transition().duration(500).style('opacity', 0))
          .on('click', (event,d) => {{
            if (!selectedModels.has(d.Model) && selectedModels.size>=5) {{
              alert('最多只能選擇 5 個裝置進行比較');
              return;
            }}
            const already = selectedModels.has(d.Model);
            if (already) selectedModels.delete(d.Model);
            else           selectedModels.add(d.Model);
            d3.select(event.currentTarget).classed('selected', !already);
            updateDetails();
          }}),
        updateSel => updateSel // Renamed for clarity
          .attr('x', d => xScale(d.Weight_g) - rScale(d.RAM_GB))
          .attr('y', d => yScale(d.Battery_mAh) - rScale(d.RAM_GB)),
        exit => exit.remove()
      );

      if (filt.length > 0) {{ // Only update domain if there's data
          xScale.domain(d3.extent(filt, d => d.Weight_g)).nice();
          yScale.domain(d3.extent(filt, d => d.Battery_mAh)).nice();
      }} else {{ // Fallback if no data, keep previous domains or set to default
          xScale.domain(d3.extent(data, d => d.Weight_g)).nice(); // Or some default like [0, MaxWeight]
          yScale.domain(d3.extent(data, d => d.Battery_mAh)).nice(); // Or [0, MaxBattery]
      }}
      xAxisG.transition().duration(500).call(d3.axisBottom(xScale));
      yAxisG.transition().duration(500).call(d3.axisLeft(yScale));
      svg.call(zoom.transform, d3.zoomIdentity); // Reset zoom on update
    }}

    // update details: table, radar, parallel
    function updateDetails() {{
      const sel = data.filter(d => selectedModels.has(d.Model));

      // clear radar & parallel paths
      rG.selectAll('.radarArea').remove();
      pG.selectAll('path.parallel-line').remove(); // Remove only lines, not axes
      pG.selectAll('g.parallel-axis').remove(); // Remove old axes for re-draw (could be updated too)


      // ---- TABLE ----
      const tbody = d3.select('#comparisonTable tbody').html('');
      if (sel.length > 0) {{
          const minWeight  = d3.min(sel, d => d.Weight_g);
          const maxRAM     = d3.max(sel, d => d.RAM_GB);
          const maxBattery = d3.max(sel, d => d.Battery_mAh);
          const maxScreen  = d3.max(sel, d => d.Screen);
          const prices     = sel.map(d => d.Price_USD);
          const maxPrice   = d3.max(prices);
          const minPrice   = d3.min(prices);

          sel.forEach(d => {{
            const row = tbody.append('tr').attr('data-model', d.Model);
            row.append('td').text(d.Model);
            const wTd = row.append('td').text(d.Weight_g);
            if (d.Weight_g === minWeight) wTd.style('background-color','lightblue');
            const rTd = row.append('td').text(d.RAM_GB);
            if (d.RAM_GB === maxRAM) rTd.style('background-color','lightgreen');
            const bTd = row.append('td').text(d.Battery_mAh);
            if (d.Battery_mAh === maxBattery) bTd.style('background-color','lightyellow');
            const sTd = row.append('td').text(d.Screen);
            if (d.Screen === maxScreen) sTd.style('background-color','lightgoldenrodyellow'); // Changed color slightly
            const pTd = row.append('td').text(`$${{d.Price_USD}}`);
            if (d.Price_USD === maxPrice) pTd.style('color','red');
            else if (d.Price_USD === minPrice) pTd.style('color','green');
          }});
      }}

      // ---- RADAR ----
      sel.forEach(d_phone => {{ // Renamed d to d_phone for clarity
        const vals = radarVars.map(v => ({{ axis: v, value: getNumericValue(d_phone[v]) || 0 }})); // Use getNumericValue, fallback to 0 if undefined for radar
        const lineRadial = d3.lineRadial()
          .radius(p => radialScale[p.axis](p.value))
          .angle((p, i) => i * slice) // Angle based on index
          .curve(d3.curveLinearClosed);
        rG.append('path')
          .datum(vals)
          .attr('class','radarArea')
          .attr('d', lineRadial)
          .attr('fill', radarColor(d_phone.Company))
          .attr('fill-opacity', 0.3)
          .attr('stroke', radarColor(d_phone.Company))
          .attr('stroke-width', 2)
          .on('mouseover', function() {{
            const color = radarColor(d_phone.Company);
            d3.select(`#comparisonTable tbody tr[data-model='${{d_phone.Model}}']`)
              .style('background-color', color)
              .style('color', '#fff');
          }})
          .on('mouseout', function() {{
            d3.select(`#comparisonTable tbody tr[data-model='${{d_phone.Model}}']`)
              .style('background-color', null)
              .style('color', null);
          }});
      }});

      // ---- PARALLEL ----
      // axes (re-draw or update logic)
      const pAxes = pG.selectAll('g.parallel-axis') // Use a class for axes
        .data(dims)
        .join(
          enter => {{
            const g = enter.append('g').attr('class', 'parallel-axis');
            g.attr('transform', dim => `translate(${{xPar(dim)}},0)`);
            g.each(function(dim) {{ // `this` is the g element
              d3.select(this).call(d3.axisLeft(yPar[dim]));
            }});
            g.append('text')
              .attr('y', -12) // Position label above axis
              .attr('x', 0)
              .style('text-anchor','middle')
              .text(dim => dim.replace('_',' ')) // Prettify label
              .style('fill','#333')
              .style('font-size', '12px')
              .style('font-weight', '500');
            return g;
          }},
          update => {{ // If axes could change (e.g. domain), update them
            update.attr('transform', dim => `translate(${{xPar(dim)}},0)`);
            update.each(function(dim) {{
              d3.select(this).transition().duration(500).call(d3.axisLeft(yPar[dim]));
            }});
            update.select('text').text(dim => dim.replace('_',' '));
            return update;
          }},
          exit => exit.remove()
        );
      

      // lines
      pG.selectAll('path.parallel-line') // Select by class
        .data(sel, d => d.Model) // Use a key function for object constancy
        .join(
          enter => enter.append('path')
            .attr('class', 'parallel-line') // Add class on enter
            .attr('fill', 'none')
            .attr('stroke-width', 1.5) // Default stroke-width
            .attr('opacity', 0.7), // Default opacity
          update => update, // No specific update attributes here, handled by .attr('d') and .attr('stroke') below
          exit => exit.remove()
        )
        .attr('d', d_phone => {{
          const points = dims.map(p_dim => {{
            const val = getNumericValue(d_phone[p_dim]); // Use the same numeric parser
            return [xPar(p_dim), yPar[p_dim](val)]; // yPar will map 'undefined' if val is undefined
          }});
          // d3.line() will skip segments where y is undefined (from yPar(undefined))
          return d3.line()(points);
        }})
        .attr('stroke', d_phone => radarColor(d_phone.Company)) // radarColor can be used for parallel too
        .on('mouseover', function(event,d_phone) {{
          d3.select(this).attr('stroke-width',3).attr('opacity',1); // Thicker line on hover
          tooltip.transition().duration(100).style('opacity',0.9);
          tooltip.html(`<strong>${{d_phone.Company}} ${{d_phone.Model}}</strong><br>` +
                       dims.map(dim => `${{dim.replace('_',' ')}}: ${{getNumericValue(d_phone[dim]) ?? 'N/A'}}`).join('<br>'))
                 .style('left',(event.pageX+10)+'px')
                 .style('top',(event.pageY-20)+'px');
        }})
        .on('mousemove', function(event) {{ // Keep tooltip position updated
          tooltip.style('left',(event.pageX+10)+'px')
                 .style('top',(event.pageY-20)+'px');
        }})
        .on('mouseout', function() {{
          d3.select(this).attr('stroke-width',1.5).attr('opacity',0.7); // Reset on mouseout
          tooltip.transition().duration(300).style('opacity',0);
        }});
    }}

    // init
    d3.select('#loading').style('display','none');
    svg.style('display','block');
    d3.selectAll('#brandFilters input').on('change', update);
    priceSelect.on('change', update);
    update(); // Initial call to render bubble chart based on default filters
    // updateDetails(); // updateDetails is called within update(), so this might be redundant here
                     // unless selectedModels could be pre-populated.
                     // Given current flow, update() -> updateDetails() is fine.
  }})();
  </script>
</body>
</html>
  """