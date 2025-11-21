import pandas as pd 
from database.postgresql_singleton_database_connector import PostgreSQLDBConnector
import os
from ydata_profiling import ProfileReport



class CreateDataFrame:
    def __init__(self,sql_query:str):

        conn= PostgreSQLDBConnector(
            db_name=os.environ.get("db_name"),
            db_host=os.environ.get("db_host"),
            db_password=os.environ.get("db_password"),
            db_port=os.environ.get("db_port"),
            db_user=os.environ.get("db_user"))
        
        self.engine=conn.get_engine()
        self.sql_query=sql_query
        self.df=None
        self.get_dataframe_from_query()

    def get_dataframe_from_query(self):
        try:
            self.df = pd.read_sql_query(self.sql_query, self.engine)
            print("Successfully Created DataFrame")
        except Exception as e :
            raise e 
    
    def create_pandas_profile_report(self):
        profile = ProfileReport(self.df, title="Data Analysis")
        profile.to_file("Dashboard.html")


