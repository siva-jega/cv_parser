from config import connection
import mysql.connector


def get_skills_from_db():
    skills = []
    db = mysql.connector.connect(pool_name="mypool")
    try:
        sql_select_Query = "select hash_id, skill_name, ancestor_ids,ancestor_names, is_discrete from parser_reference_assoc"
        cursor = db.cursor()
        cursor.execute(sql_select_Query)
        records = cursor.fetchall()
        for row in records:
            skills.append(
                {
                    "hash_id": row[0],
                    "skill_name": row[1],
                    "ancestor_ids": row[2],
                    "ancestor_names": row[3],
                    "is_discrete": row[4],
                }
            )
        db.close()
    except Exception as err:
        print("Error Connecting MySQL table:- ", err)

    return skills