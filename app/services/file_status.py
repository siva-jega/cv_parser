from flask.json import jsonify
import mysql.connector
import json

from flask_jwt_extended import get_jwt_identity


def file_status(job_id):
    current_user = get_jwt_identity()
    db = mysql.connector.connect(pool_name="mypool")
    one = str(job_id)
    dump_data = None
    sql_select_Query = f"SELECT count(*) as completed, total_files from multi_uploads where job_id = '{one}' group by job_id, total_files"
    cursor = db.cursor()
    cursor.execute(sql_select_Query)
    status = cursor.fetchall()
    sql_select_Query = (
        f"select db_file_status from multi_uploads where job_id = '{job_id}'"
    )
    cursor.execute(sql_select_Query)
    results = cursor.fetchall()
    db.close()

    file_stat = "\n".join([x[0] for x in results])
    try:
        res = {
            "current_status": f"{status[0][0]} of {status[0][1]} done",
            "filestatus": file_stat,
        }
    except:
        text = {
            "current_status": f"0 ...Please wait",
            "filestatus": "Please wait for a min",
        }
        return jsonify(text), 200
    dump_data = json.dumps(res)
    return dump_data