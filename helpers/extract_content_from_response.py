import re
class ExtractContent:
    def __init__(self,response:str):
        self.text=response

    def get_sql_query(self):
        sql_pattern = r"```sql(.*?)```"
        sql_match = re.search(sql_pattern, self.text, re.DOTALL)
        sql_query = sql_match.group(1).strip() if sql_match else None
        return sql_query

    def get_query_explanation(self):
        exp_pattern = r"```.*?```(.*?)(?=Suggested chart types:)"
        exp_match = re.search(exp_pattern, self.text, re.DOTALL)
        explanation = exp_match.group(1).strip() if exp_match else None
        return explanation
    