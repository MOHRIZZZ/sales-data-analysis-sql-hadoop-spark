This is our final project for the ADBMS course, made by Mohriz Baloch, Muhammad Haris and Muhammad Ovais.

It is a small sales CRM. The deals are stored in PostgreSQL, Hadoop counts how many deals each salesperson won, and Spark finds the revenue and which source brings the most won deals. There is also a simple website that shows everything in one place.

The website is here: https://mohrizzz.github.io/sales-data-analysis-sql-hadoop-spark/

The online website is a demo that does the same steps in your browser on the same 10,000 deals. To run the real Hadoop and Spark and add deals, use the Linux version below.

To run it on Ubuntu (22.04 or 24.04), type these in the terminal:

    git clone https://github.com/MOHRIZZZ/sales-data-analysis-sql-hadoop-spark.git
    cd sales-data-analysis-sql-hadoop-spark
    ./setup.sh
    ./start.sh

When it starts, the terminal shows the address to open in your browser. You only need setup.sh the first time. It takes a while because Hadoop is about 700 MB. Keep the project in a folder with no spaces in its path, because Hadoop has problems with them.

We used 10,000 deals, which are in data/deals.csv. They are randomly generated, not real sales. Out of these, 4,052 were won: Ali won 1,386, Usman 1,365 and Sara 1,301. Ali also has the highest revenue, 7,293,308. These are the same numbers as in our report and slides.

The database is in sales_database.sql, and load_data.sql loads the 10,000 deals into it. The mapper and reducer are in the hadoop folder, the Spark queries are in the spark folder, and the website is app.py with its page in templates. The online page is in the docs folder. Hadoop_and_Spark.py is our first version, which runs on Google Colab.
