# F1 End-to-End Analytics Project
![F1 Stock](./assets/f1stock.jpg)


A comprehensive ETLExtract, Transform, Load pipeline for migrating Formula 1 racing data from CSV files to PostgreSQL and then to Snowflake data warehouse.

##Project Overview

This project provides a complete data pipeline for processing Formula 1 racing data, including:
- **Data extraction**: reading F1 data from CSV files
- **Data loading**: loading data into PostgreSQL database
- **Data transformation**: cleaning, joining, and transforming F1 data
- **Data visualization**: on powerbi

##Data Sources
kaggle
![A1](./assets/A1.png)
![A2](./assets/A2.png)
The project processes the following F1 racing data tables:
- **Races**: Race information, dates, and circuit details
- **Drivers**: Driver profiles and statistics
- **Constructors**: Team information
- **Results**: Race results and finishing positions
- **Driver Standings**: Championship standings for drivers
- **Constructor Standings**: Championship standings for teams
- **Seasons**: Yearly season information

### Prerequisites

- Python 3.8+
- PostgreSQL database
- Snowflake account
- Required Python packages (see Installation section)

### Installation

1. **Clone the repository**
  


2. **Create virtual environment**

3. **Install dependencies**
   ```bash
   uv add install psycopg2-binary pandas snowflake-connector-python python-dotenv
   ```

4. **Set up environment variables**
   Create a `.env` file in the project root:
   ```env
   # PostgreSQL Configuration
   DB_URL=postgresql://username:password@localhost:5432/database_name
   
   # Snowflake Configuration
   SNOWFLAKE_USER=your_username
   SNOWFLAKE_PASSWORD=your_password
   SNOWFLAKE_ACCOUNT=your_account
   SNOWFLAKE_WAREHOUSE=your_warehouse
   SNOWFLAKE_DATABASE=your_database
   SNOWFLAKE_SCHEMA=your_schema
   ```

