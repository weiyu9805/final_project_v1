graph_instructions = {
    "bar": """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8">
  <script src="https://d3js.org/d3.v7.min.js"></script>
  <style>
    body { font-family: sans-serif; }
    .chart-title { text-anchor: middle; font-size: 20px; font-weight: bold; }
    .axis-label { font-size: 12px; fill: #333; }
    .legend { font-size: 12px; }
    .tooltip {
      position: absolute;
      padding: 6px 10px;
      background: rgba(0,0,0,0.7);
      color: #fff;
      border-radius: 4px;
      pointer-events: none;
      font-size: 12px;
      opacity: 0;
      transition: opacity 0.2s;
    }
  </style>
</head>
<body>
  <div id="tooltip" class="tooltip"></div>
  <svg width="800" height="520"></svg>
  <script>
    const data = [
      { shop: "馬克伙鍋-嘉義北門店", male: 803.95, female: 834.12 },
      { shop: "馬克伙鍋-屏東太平洋店", male: 600.00, female: 480.00 }
    ];

    const svg = d3.select("svg");
    const width  = +svg.attr("width");
    const height = +svg.attr("height");
    const margin = { top: 60, right: 20, bottom: 80, left: 70 };
    const chartWidth  = width  - margin.left - margin.right;
    const chartHeight = height - margin.top  - margin.bottom;

    // Title
    svg.append("text")
      .attr("class", "chart-title")
      .attr("x", width/2)
      .attr("y", margin.top/2)
      .text("各分店男女平均消費比較");

    const g = svg.append("g")
      .attr("transform", `translate(${margin.left},${margin.top})`);

    // Scales
    const x0 = d3.scaleBand()
      .domain(data.map(d => d.shop))
      .range([0, chartWidth])
      .paddingInner(0.2);

    const x1 = d3.scaleBand()
      .domain(["male","female"])
      .range([0, x0.bandwidth()])
      .padding(0.1);

    const y = d3.scaleLinear()
      .domain([0, d3.max(data, d => Math.max(d.male, d.female)) * 1.1])
      .nice()
      .range([chartHeight, 0]);

    const color = d3.scaleOrdinal()
      .domain(["male","female"])
      .range(["#4c78a8","#54a24b"]);

    // X Axis
    g.append("g")
      .attr("transform", `translate(0,${chartHeight})`)
      .call(d3.axisBottom(x0))
     .selectAll("text")
      .attr("transform", "rotate(-20)")
      .style("text-anchor", "end");

    // X Axis Label
    svg.append("text")
      .attr("class", "axis-label")
      .attr("x", margin.left + chartWidth/2)
      .attr("y", height - 20)
      .attr("text-anchor", "middle")
      .text("分店名");

    // Y Axis
    g.append("g")
      .call(d3.axisLeft(y));

    // Y Axis Label
    svg.append("text")
      .attr("class", "axis-label")
      .attr("transform", `translate(15,${margin.top + chartHeight/2}) rotate(-90)`)
      .attr("text-anchor", "middle")
      .text("平均消費");

    // Tooltip
    const tooltip = d3.select("#tooltip");

    // Bars
    const shopGroups = g.selectAll(".shop-group")
      .data(data)
      .enter().append("g")
        .attr("class", "shop-group")
        .attr("transform", d => `translate(${x0(d.shop)},0)`);

    shopGroups.selectAll("rect")
      .data(d => ["male","female"].map(key => ({ key, value: d[key], shop: d.shop })))
      .enter().append("rect")
        .attr("x", d => x1(d.key))
        .attr("y", d => y(d.value))
        .attr("width", x1.bandwidth())
        .attr("height", d => chartHeight - y(d.value))
        .attr("fill", d => color(d.key))
      .on("mouseover", (event, d) => {
        tooltip.style("opacity", 1)
          .html(`${d.shop}<br/>${d.key === "male" ? "男" : "女"}：${d.value.toFixed(2)}`)
          .style("left", (event.pageX + 10) + "px")
          .style("top",  (event.pageY + 10) + "px");
      })
      .on("mouseout", () => tooltip.style("opacity", 0));

    // Legend
    const legend = svg.append("g")
      .attr("class", "legend")
      .attr("transform", `translate(${margin.left}, ${margin.top - 10})`);

    ["male","female"].forEach((key, i) => {
      const gLeg = legend.append("g")
        .attr("transform", `translate(${i*100},0)`);
      gLeg.append("rect")
        .attr("x", 0).attr("y", -12)
        .attr("width", 12).attr("height", 12)
        .attr("fill", color(key));
      gLeg.append("text")
        .attr("x", 18).attr("y", 0)
        .attr("alignment-baseline", "middle")
        .text(key === "male" ? "男" : "女");
    });
  </script>
</body>
</html>
""",
    "horizontal_bar": """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8">
  <title>各商品銷售額水平條狀圖</title>
  <script src="https://d3js.org/d3.v7.min.js"></script>
  <style>
    body { font-family: sans-serif; }
    .chart-title { text-anchor: middle; font-size: 20px; font-weight: bold; }
    .axis-label { font-size: 12px; fill: #333; }
    .tooltip {
      position: absolute;
      padding: 6px 10px;
      background: rgba(0,0,0,0.7);
      color: #fff;
      border-radius: 4px;
      pointer-events: none;
      font-size: 12px;
      opacity: 0;
      transition: opacity 0.2s;
    }
  </style>
</head>
<body>
  <div id="tooltip" class="tooltip"></div>
  <svg width="700" height="400"></svg>
  <script>
    // 範例資料：三筆品類與銷售額
    const data = [
      { category: "電子產品", value: 120000 },
      { category: "家具",     value: 95000  },
      { category: "服飾",     value: 78000  }
    ];

    const svg = d3.select("svg");
    const width  = +svg.attr("width");
    const height = +svg.attr("height");
    const margin = { top: 60, right: 30, bottom: 50, left: 100 };
    const chartWidth  = width  - margin.left - margin.right;
    const chartHeight = height - margin.top  - margin.bottom;

    // Title
    svg.append("text")
      .attr("class", "chart-title")
      .attr("x", width / 2)
      .attr("y", margin.top / 2)
      .text("各商品銷售額水平條狀圖");

    const g = svg.append("g")
      .attr("transform", `translate(${margin.left},${margin.top})`);

    // Y 軸：類別
    const y = d3.scaleBand()
      .domain(data.map(d => d.category))
      .range([0, chartHeight])
      .padding(0.2);

    // X 軸：值
    const x = d3.scaleLinear()
      .domain([0, d3.max(data, d => d.value) * 1.1])
      .nice()
      .range([0, chartWidth]);

    // 繪製 Y 軸
    g.append("g")
      .call(d3.axisLeft(y));

    // 繪製 X 軸
    g.append("g")
      .attr("transform", `translate(0,${chartHeight})`)
      .call(d3.axisBottom(x).ticks(5).tickFormat(d3.format(",f")));

    // X 軸標籤
    svg.append("text")
      .attr("class", "axis-label")
      .attr("x", margin.left + chartWidth / 2)
      .attr("y", height - 10)
      .attr("text-anchor", "middle")
      .text("銷售額");

    // Tooltip
    const tooltip = d3.select("#tooltip");

    // 繪製水平條
    g.selectAll(".bar")
      .data(data)
      .enter().append("rect")
        .attr("class", "bar")
        .attr("y", d => y(d.category))
        .attr("height", y.bandwidth())
        .attr("x", 0)
        .attr("width", d => x(d.value))
        .attr("fill", "#4c78a8")
      .on("mouseover", (event, d) => {
        tooltip.style("opacity", 1)
          .html(`${d.category}<br/>${d.value.toLocaleString()} 元`)
          .style("left",  (event.pageX + 10) + "px")
          .style("top",   (event.pageY + 10) + "px");
      })
      .on("mouseout", () => {
        tooltip.style("opacity", 0);
      });
  </script>
</body>
</html>
""",

    "line": """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8">
  <title>雙店月度銷售折線圖 (Canvas / Chart.js)</title>
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <style>
    body {
      font-family: sans-serif;
      max-width: 700px;
      margin: 40px auto;
      text-align: center;
    }
    canvas {
      background: #fff;
      box-shadow: 0 0 10px rgba(0,0,0,0.1);
    }
  </style>
</head>
<body>
  <h2>雙店月度銷售折線圖（1–9 月）</h2>
  <canvas id="salesChart" width="700" height="400"></canvas>
  <script>
    const ctx = document.getElementById('salesChart').getContext('2d');

    // 實際資料：1～9 月
    const months = ['1月','2月','3月','4月','5月','6月','7月','8月','9月'];
    const chiayiSales = [80000, 100000, 75000, 73000, 68000, 39000, /*7*/65000, /*8*/95000, /*9*/69000];
    const pingtongSales = [20000, 18000, 40000, 27000, 52000, 67000, /*7*/65000, /*8*/95000, /*9*/69000];

    new Chart(ctx, {
      type: 'line',
      data: {
        labels: months,
        datasets: [
          {
            label: '嘉義北門店',
            data: chiayiSales,
            borderColor: '#5470C6',
            backgroundColor: 'transparent',
            pointRadius: 4,
            tension: 0.3
          },
          {
            label: '屏東太平洋店',
            data: pingtongSales,
            borderColor: '#91CC75',
            backgroundColor: 'transparent',
            pointRadius: 4,
            tension: 0.3
          }
        ]
      },
      options: {
        plugins: {
          title: {
            display: true,
            text: '1–9 月雙店銷售比較',
            font: {
              size: 18,
              weight: 'bold'
            }
          },
          tooltip: {
            callbacks: {
              label: ctx => `${ctx.dataset.label}：${ctx.formattedValue.replace(/\B(?=(\d{3})+(?!\d))/g, ",")}`
            }
          }
        },
        scales: {
          x: {
            title: {
              display: true,
              text: '月份'
            }
          },
          y: {
            title: {
              display: true,
              text: '銷售額 (NT$)'
            },
            ticks: {
              callback: v => v.toLocaleString()
            },
            beginAtZero: true
          }
        }
      }
    });
  </script>
</body>
</html>
""",

    "pie": """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8">
  <title>Pie Chart with Title</title>
  <script src="https://d3js.org/d3.v7.min.js"></script>
  <style>
    body { font-family: sans-serif; }
    .tooltip {
      position: absolute;
      padding: 6px 10px;
      background: rgba(0,0,0,0.7);
      color: #fff;
      border-radius: 4px;
      pointer-events: none;
      font-size: 12px;
      opacity: 0;
      transition: opacity 0.2s;
    }
    .slice path { stroke: #fff; stroke-width: 1px; }
    .chart-title { font-size: 20px; font-weight: bold; text-anchor: middle; }
  </style>
</head>
<body>
  <div id="tooltip" class="tooltip"></div>
  <svg width="600" height="650"></svg>
  <script>
    const data = [
      { name: "others",               value: 400000 },
      { name: "vegetables",           value: 1500000 },
      { name: "grocery",              value: 2000000 },
      { name: "seafood",              value: 800000 },
      { name: "meat",                 value: 3000000 },
      { name: "seasonings",           value: 2500000 },
      { name: "hotpot ingredients",   value: 2123315 }
    ];

    const svg = d3.select("svg");
    const width = +svg.attr("width");
    const height = +svg.attr("height");
    const titleHeight = 50;
    const radius = Math.min(width, height - titleHeight) / 2 * 0.8;
    const color = d3.scaleOrdinal(d3.schemeCategory10);

    // Title inside SVG
    svg.append("text")
      .attr("class", "chart-title")
      .attr("x", width / 2)
      .attr("y", 30)
      .text("Sales distribution by product category");

    const g = svg.append("g")
      .attr("transform", `translate(${width/2},${(height + titleHeight)/2 - titleHeight})`);

    const tooltip = d3.select("#tooltip");

    const pie = d3.pie()
      .sort(null)
      .value(d => d.value);

    const arc = d3.arc()
      .innerRadius(0)
      .outerRadius(radius);

    // Draw slices with tooltip
    g.selectAll("path.slice")
      .data(pie(data))
      .enter().append("path")
        .attr("class", "slice")
        .attr("d", arc)
        .attr("fill", d => color(d.data.name))
        .on("mouseover", (event, d) => {
          tooltip.style("opacity", 1)
            .html(`${d.data.name}<br/>${d.data.value.toLocaleString()}`)
            .style("left", (event.pageX + 10) + "px")
            .style("top",  (event.pageY + 10) + "px");
        })
        .on("mouseout", () => tooltip.style("opacity", 0));
  </script>
</body>
</html>
""",

    "scatter": """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8">
  <title>Penguins Scatterplot</title>
  <script src="https://d3js.org/d3.v7.min.js"></script>
  <style>
    body {
      font-family: sans-serif;
    }
    .axis path,
    .axis line {
      stroke: #999;
    }
    .legend rect {
      stroke: #333;
      stroke-width: 1px;
    }
    .tooltip {
      position: absolute;
      padding: 6px;
      background: rgba(0,0,0,0.7);
      color: #fff;
      border-radius: 4px;
      pointer-events: none;
      opacity: 0;
      transition: opacity 0.2s;
      font-size: 12px;
    }
  </style>
</head>
<body>
  <div id="chart"></div>
  <div id="tooltip" class="tooltip"></div>

  <script>
    // 範例資料，實際可改成讀取 CSV/JSON
    const data = [
      {species:"Adelie",    flipper:181, body_mass:3750},
      {species:"Adelie",    flipper:186, body_mass:3800},
      // … 這裡放完整資料 …
      {species:"Chinstrap", flipper:195, body_mass:3450},
      {species:"Chinstrap", flipper:200, body_mass:3700},
      // …
      {species:"Gentoo",    flipper:210, body_mass:4500},
      {species:"Gentoo",    flipper:220, body_mass:5500},
      // …
    ];

    const margin = {top: 40, right: 120, bottom: 50, left: 60},
          width  = 700 - margin.left - margin.right,
          height = 500 - margin.top - margin.bottom;

    const svg = d3.select("#chart")
      .append("svg")
        .attr("width", width + margin.left + margin.right)
        .attr("height", height + margin.top + margin.bottom)
      .append("g")
        .attr("transform", `translate(${margin.left},${margin.top})`);

    // 建立 x, y 比例尺
    const x = d3.scaleLinear()
      .domain(d3.extent(data, d => d.flipper)).nice()
      .range([0, width]);

    const y = d3.scaleLinear()
      .domain(d3.extent(data, d => d.body_mass)).nice()
      .range([height, 0]);

    // 顏色 scale
    const color = d3.scaleOrdinal()
      .domain(["Adelie","Chinstrap","Gentoo"])
      .range(["#1f77b4","#ff7f0e","#2ca02c"]);

    // 座標軸
    const xAxis = d3.axisBottom(x),
          yAxis = d3.axisLeft(y);

    svg.append("g")
        .attr("class","axis")
        .attr("transform", `translate(0,${height})`)
        .call(xAxis)
      .append("text")
        .attr("x", width/2).attr("y", 40)
        .attr("fill","#333")
        .attr("text-anchor","middle")
        .text("flipper_length_mm");

    svg.append("g")
        .attr("class","axis")
        .call(yAxis)
      .append("text")
        .attr("transform","rotate(-90)")
        .attr("x",-height/2).attr("y",-45)
        .attr("fill","#333")
        .attr("text-anchor","middle")
        .text("body_mass_g");

    // tooltip
    const tooltip = d3.select("#tooltip");

    // 畫點
    svg.selectAll("circle")
      .data(data)
      .enter()
      .append("circle")
        .attr("cx", d => x(d.flipper))
        .attr("cy", d => y(d.body_mass))
        .attr("r", 5)
        .attr("fill", d => color(d.species))
        .attr("opacity", 0.8)
      .on("mouseover", (event, d) => {
        tooltip
          .style("opacity", 1)
          .html(`<strong>${d.species}</strong><br/>flipper: ${d.flipper}<br/>body mass: ${d.body_mass}`)
          .style("left", (event.pageX + 10) + "px")
          .style("top",  (event.pageY + 10) + "px");
      })
      .on("mouseout", () => {
        tooltip.style("opacity", 0);
      });

    // 圖例
    const legend = svg.append("g")
      .attr("class","legend")
      .attr("transform", `translate(${width+20},0)`);

    const species = color.domain();
    species.forEach((s,i) => {
      const g = legend.append("g")
        .attr("transform", `translate(0, ${i*25})`);
      g.append("rect")
        .attr("width", 18).attr("height", 18)
        .attr("fill", color(s));
      g.append("text")
        .attr("x", 24).attr("y", 14)
        .text(s);
    });

    // 標題
    svg.append("text")
      .attr("x", width/2).attr("y", -10)
      .attr("text-anchor", "middle")
      .attr("font-size", "16px")
      .text("Scatterplot of body_mass_g vs flipper_length_mm");
  </script>
</body>
</html>
""",

    "bubble_scatter": """請注意，色塊條必須要包含在 html 中
<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8">
  <title>Mobile Weight vs. Battery Capacity</title>
  <script src="https://d3js.org/d3.v7.min.js"></script>
  <style>
    body { font-family: sans-serif; }
    .axis-label { font-size: 12px; }
    .title { font-size: 18px; font-weight: bold; text-anchor: middle; }
    .legend-title { font-size: 12px; font-weight: bold; }
    .tooltip {
      position: absolute;
      padding: 6px;
      background: rgba(0,0,0,0.7);
      color: #fff;
      font-size: 12px;
      border-radius: 4px;
      pointer-events: none;
      opacity: 0;
    }
  </style>
</head>
<body>
  <div id="tooltip" class="tooltip"></div>
  <svg id="chart"></svg>
  <script>
    // 加大右邊空白，移出色塊條
    const margin = { top: 60, right: 200, bottom: 60, left: 60 };
    const width  = 800 - margin.left - margin.right;
    const height = 500 - margin.top  - margin.bottom;
    const formatComma = d3.format(",");

    const svg = d3.select("#chart")
      .attr("width",  width  + margin.left + margin.right)
      .attr("height", height + margin.top  + margin.bottom)
     .append("g")
      .attr("transform", `translate(${margin.left},${margin.top})`);

    const data = [
      { weight: 150, capacity: 3000, price: 299, ram: 4 },
      { weight: 180, capacity: 3500, price: 399, ram: 6 },
      { weight: 200, capacity: 4000, price: 499, ram: 8 },
      { weight: 220, capacity: 4500, price: 599, ram: 8 },
      { weight: 250, capacity: 5000, price: 699, ram: 12 },
      { weight: 300, capacity: 6000, price: 799, ram: 12 },
      { weight: 400, capacity: 7000, price: 899, ram: 16 },
      { weight: 500, capacity: 8000, price: 999, ram: 16 },
      { weight: 600, capacity:10000, price:1099, ram: 16 }
    ];

    const xScale = d3.scaleLinear()
      .domain(d3.extent(data, d => d.weight)).nice()
      .range([0, width]);
    const yScale = d3.scaleLinear()
      .domain(d3.extent(data, d => d.capacity)).nice()
      .range([height, 0]);
    const rScale = d3.scaleSqrt()
      .domain(d3.extent(data, d => d.price))
      .range([5, 30]);
    const cScale = d3.scaleSequential(d3.interpolateViridis)
      .domain(d3.extent(data, d => d.ram));

    // X 軸
    svg.append("g")
      .attr("transform", `translate(0,${height})`)
      .call(d3.axisBottom(xScale).tickFormat(formatComma))
     .append("text")
      .attr("class", "axis-label")
      .attr("x", width/2).attr("y", 40)
      .attr("fill", "black")
      .text("Weight (g)");

    // Y 軸
    svg.append("g")
      .call(d3.axisLeft(yScale).tickFormat(formatComma))
     .append("text")
      .attr("class", "axis-label")
      .attr("transform", "rotate(-90)")
      .attr("x", -height/2).attr("y", -40)
      .attr("fill", "black")
      .text("Battery Capacity (mAh)");

    // 標題
    svg.append("text")
      .attr("class", "title")
      .attr("x", width/2)
      .attr("y", -20)
      .text("Mobile Weight vs. Battery Capacity");

    // Tooltip
    const tooltip = d3.select("#tooltip");

    // 繪製氣泡
    svg.selectAll("circle")
      .data(data)
      .join("circle")
        .attr("cx", d => xScale(d.weight))
        .attr("cy", d => yScale(d.capacity))
        .attr("r",  d => rScale(d.price))
        .attr("fill", d => cScale(d.ram))
        .attr("opacity", 0.6)
        .attr("stroke", "#555")
      .on("mouseover", (event, d) => {
        tooltip
          .style("opacity", 1)
          .html(`
            Weight: ${d.weight} g<br/>
            Battery: ${d.capacity} mAh<br/>
            Price: $${formatComma(d.price)}<br/>
            RAM: ${d.ram} GB
          `)
          .style("left", (event.pageX + 10) + "px")
          .style("top", (event.pageY + 10) + "px");
      })
      .on("mouseout", () => {
        tooltip.style("opacity", 0);
      });

    // 只保留 RAM 色塊條，並移到右側
    const legendCol = svg.append("g")
      .attr("transform", `translate(${width + 40},0)`);
    legendCol.append("text")
      .attr("class", "legend-title")
      .attr("x", 0).attr("y", -10)
      .text("RAM (GB)");

    const legendHeight = 150;
    const defs = svg.append("defs");
    const grad = defs.append("linearGradient")
      .attr("id", "ramGrad")
      .attr("x1","0%").attr("y1","100%")
      .attr("x2","0%").attr("y2","0%");
    const rDom = cScale.domain();
    for (let t=0; t<=1; t+=0.25) {
      grad.append("stop")
        .attr("offset", `${t*100}%`)
        .attr("stop-color", cScale(rDom[0] + t*(rDom[1]-rDom[0])));
    }

    legendCol.append("rect")
      .attr("width", 20)
      .attr("height", legendHeight)
      .style("fill", "url(#ramGrad)");

    const legendScale = d3.scaleLinear()
      .domain(rDom)
      .range([legendHeight, 0]);
    legendCol.append("g")
      .attr("transform", `translate(20,0)`)
      .call(d3.axisRight(legendScale).ticks(4).tickFormat(d => d + " GB"));

  </script>
</body>
</html>
""",

    "radar": """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8">
  <title>Radar Chart</title>
  <script src="https://d3js.org/d3.v7.min.js"></script>
  <style>
    body { font-family: sans-serif; position: relative; }
    .axis line, .axis path { stroke: #999; }
    .axis text { fill: #333; font-size: 12px; }
    .legend { font-size: 14px; }
    .legend rect { stroke: #555; stroke-width: 1; }
    .tooltip {
      position: absolute;
      padding: 6px;
      background: rgba(0,0,0,0.7);
      color: #fff;
      font-size: 12px;
      border-radius: 4px;
      pointer-events: none;
      opacity: 0;
      transition: opacity 0.2s;
      z-index: 999;
    }
  </style>
</head>
<body>
  <div id="tooltip" class="tooltip"></div>
  <svg id="radar"></svg>
  <script>
    // 設定
    const width = 600, height = 600, margin = 60;
    const radius = Math.min(width, height) / 2 - margin;
    const levels = 5;
    const tooltip = d3.select('#tooltip');

    // svg 畫布
    const svg = d3.select('#radar')
      .attr('width', width)
      .attr('height', height)
      .append('g')
        .attr('transform', `translate(${width/2},${height/2})`);

    // 維度與資料
    const categories = ['Back Camera (MP)','Front Camera (MP)','Screen Size (inch)','RAM (GB)','Mobile weight (g)','Battery (mAh)'];
    const data = [
      { brand: 'Apple',   values: [12, 12, 6.1, 6, 189, 3095], color: '#4c78a8' },
      { brand: 'Samsung', values: [108,40, 6.5, 8, 203, 5000], color: '#54a24b' },
      { brand: 'Oppo',    values: [50, 32, 6.4,12, 180, 4500], color: '#e45756' }
    ];

    // 動態最大值與比例尺
    const maxValues = categories.map((_, i) => d3.max(data, d => d.values[i]));
    const angleSlice = Math.PI * 2 / categories.length;
    const scales = maxValues.map(max =>
      d3.scaleLinear().domain([0, max * 1.1]).range([0, radius])
    );

    // 同心圈
    for (let lvl = 1; lvl <= levels; lvl++) {
      svg.append('circle')
        .attr('r', radius * (lvl/levels))
        .attr('fill', 'none')
        .attr('stroke', '#bbb')
        .attr('stroke-dasharray', '2,2');
    }

    // 軸線與標籤
    const axis = svg.selectAll('.axis').data(categories).enter().append('g').attr('class','axis');
    axis.append('line')
      .attr('x1',0).attr('y1',0)
      .attr('x2',(_,i) => radius * Math.cos(angleSlice*i - Math.PI/2))
      .attr('y2',(_,i) => radius * Math.sin(angleSlice*i - Math.PI/2))
      .attr('stroke','#999');
    axis.append('text')
      .attr('x',(_,i) => (radius+10)*Math.cos(angleSlice*i - Math.PI/2))
      .attr('y',(_,i) => (radius+10)*Math.sin(angleSlice*i - Math.PI/2))
      .attr('text-anchor','middle')
      .text(d=>d)
      .call(t=>t.each(function(){ const y=+d3.select(this).attr('y'); if(y>0) d3.select(this).attr('dy','0.75em'); else d3.select(this).attr('dy','-0.25em'); }));

    // 多邊形路徑生成器
    const radarLine = d3.lineRadial().curve(d3.curveLinearClosed)
      .radius((d,i) => scales[i](d)).angle((_,i) => i * angleSlice);

    // 畫多邊形與節點
    data.forEach(d=>{
      // 多邊形
      svg.append('path')
        .datum(d.values)
        .attr('d',radarLine)
        .attr('fill',d.color).attr('fill-opacity',0.3)
        .attr('stroke',d.color).attr('stroke-width',2);
    });
    // 繪製節點並加入互動，並最後 bring to front
    data.forEach(d=>{
      svg.selectAll(`.dots-${d.brand}`)
        .data(d.values).enter().append('circle')
          .attr('class',`dots-${d.brand}`)
          .attr('r',6)
          .attr('fill',d.color)
          .attr('transform',(v,i)=>`rotate(${(i*angleSlice)*180/Math.PI - 90}) translate(${scales[i](v)},0)`)
          .on('mouseover',(event,v)=>{
            const i = d.values.indexOf(v);
            tooltip.style('opacity',1)
              .html(`<strong>${d.brand}</strong><br/>${categories[i]}: ${v}`)
              .style('left', `${event.pageX + 10}px`)
              .style('top',  `${event.pageY + 10}px`);
          })
          .on('mouseout',()=> tooltip.style('opacity',0));
    });
    // Bring all circles (nodes) to front
    svg.selectAll('circle').raise();

    // 圖例
    const legend = svg.append('g').attr('class','legend').attr('transform',`translate(${-width/2+20},${-height/2+20})`);
    data.forEach((d,i)=>{
      const g = legend.append('g').attr('transform',`translate(0,${i*20})`);
      g.append('rect').attr('width',12).attr('height',12).attr('fill',d.color);
      g.append('text').attr('x',16).attr('y',10).text(d.brand);
    });
  </script>
</body>
</html>
"""
}