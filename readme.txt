========================================
Mobiviz System Overview
========================================

## Table of Contents

1. Project Introduction
2. Core Features
3. Environment Requirements
4. Installation & Setup
5. Usage Instructions

========================================
1. Project Introduction
========================================
   Mobiviz is a system that combines an interactive visual dashboard with an LLM-powered Q\&A engine to help consumers quickly make the best choice among countless smartphone specifications and prices.

* The frontend provides an **Interactive Visualizations Dashboard** that replaces traditional bubbles with brand logos. Users can intuitively compare models based on Mobile Weight (X-axis), Battery Capacity (Y-axis), and RAM (logo size). Users can also filter by Brand and Price Range, then select up to five devices to view a side-by-side comparison in both Radar Chart and Parallel Coordinates Chart.
* The backend follows a Retrieval-Augmented Generation (RAG) workflow, integrating a PostgreSQL database with ChatGPT 4o-mini. User queries phrased in natural language are automatically converted into SQL, relevant data is retrieved, and the LLM generates an explainable text response together with corresponding visualizations (bar charts, horizontal bar charts, line charts, pie charts, scatter plots, bubble charts, radar charts, etc.) to provide personalized recommendations and analysis.

========================================
2. Core Features
========================================

1. **Interactive Visualizations Dashboard**

   * Brand logos appear on a Bubble Chart:

     * X-axis: Mobile Weight (g)
     * Y-axis: Battery Capacity (mAh)
     * Logo size: RAM (GB)
   * Filter devices by **Brand** and **Price Range (USD)**.
   * Users can select up to 5 phones directly on the chart:

     * A **Radar Chart** appears on the side to compare five metrics: Weight, RAM, Battery, Screen Size, and Price.
     * A **Parallel Coordinates Chart** also appears to plot each selected device’s specs (Weight, RAM, Front Camera, Back Camera, Battery, Screen, Price, Launched Year) as continuous lines, with top values highlighted.
   * Helps consumers compare phone features across multiple dimensions and quickly identify the devices that meet their needs.

2. **LLM‐Powered Q\&A System (Enhanced by RAG)**

   * Users ask questions in natural language, for example:

     * “List all smartphones in the U.S. market priced under \$600 USD with a rear camera resolution above 50MP.”
     * “Compare Apple, Samsung, and Oppo across five metrics: RAM, Battery Capacity, Mobile Weight, Screen Size, and Back-Camera MP.”
   * System workflow:

     1. **Parse Question → Generate SQL**
        Use backend logic or the LLM to convert natural-language conditions into an appropriate SQL query.
     2. **Database Retrieval**
        Retrieve matching records from a PostgreSQL database (populated from multiple CSV files), fetching the relevant smartphone specs and price columns.
     3. **LLM Generates Answer**
        ChatGPT 4o-mini receives the query results and composes an explainable text response, adding any recommended insights.
     4. **Dynamically Generate Visualizations**
        Based on the returned data, produce the appropriate chart type (bar, scatter, bubble, radar, etc.) and embed it in the response.
   * Supports multiple chart types:

     * Long Bar Chart
     * Horizontal Bar Chart
     * Line Chart
     * Pie Chart
     * Scatter Plot
     * Bubble Chart
     * Radar Chart

========================================
3. Environment Requirements
========================================

* **Operating System**: Windows
* **Python**: 3.9.19
* **PostgreSQL**: Version 16 (default port 5432; if customized, refer to your .env)

**Python Packages (listed in `requirements.txt`)**:

========================================
4. Installation & Setup
========================================

1. Create the table schema in your designated database**

   CREATE TABLE public.mobiles (
     company_name          VARCHAR(50)    NOT NULL,
     model_name            VARCHAR(100)   NOT NULL,
     mobile_weight_g       NUMERIC(6,1),          -- Weight in grams (1 decimal place)
     ram_gb                NUMERIC(3,1),          -- RAM in GB (1 decimal place)
     front_camera_mp       NUMERIC(9,1),          -- Front camera in MP (1 decimal place)
     back_camera_mp        NUMERIC(9,1),          -- Rear camera in MP (1 decimal place)
     processor             VARCHAR(100),          -- Processor model
     battery_capacity_mah  NUMERIC(6,1),          -- Battery capacity in mAh
     screen_size_inch      NUMERIC(4,1),          -- Screen size in inches (1 decimal place)
     price_pakistan_pkr    NUMERIC(12,2),         -- Price in Pakistani Rupees
     price_india_inr       NUMERIC(12,2),         -- Price in Indian Rupees
     price_china_cny       NUMERIC(12,2),         -- Price in Chinese Yuan (CNY)
     price_usa_usd         NUMERIC(12,2),         -- Price in US Dollars (USD)
     price_dubai_aed       NUMERIC(12,2),         -- Price in UAE Dirham (AED)
     launched_year         INTEGER,               -- Launch year
     PRIMARY KEY (company_name, model_name)
   );

2. **Import data from `data/cleaned_mobiles_dataset.csv` into the `mobiles` table**

3. **Create your PostgreSQL connection URL according to `.env.example`**

========================================
5. Usage Instructions
========================================

1. **Run Locally**

   * Install all required Python packages from `requirements.txt`.

     ```bash
     pip install -r requirements.txt
     ```
   * In a terminal, run:

     ```bash
     streamlit run app.py
     ```
   * A browser window will open automatically with the interactive dashboard and Q\&A interface.

2. **Use the Deployed Web Version Directly**
   Visit:

   ```
   https://ulun666.streamlit.app/
   ```