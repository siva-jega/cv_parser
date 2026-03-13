# Flask- Parser Engine

create virtual environment. Use virtualenv-win or pyenv or virtualenv-wrapper
switch to your environment

Make sure you have MySQL installed and make the configuration changes on the config for your mysql server

```sh
cd app
pip install -r requirements.txt
python main.py
```
Git Hub : 
https : https://github.com/itsyourskill/parser.git
SSH : git@github.com:itsyourskill/parser.git
Git clone : gh repo clone itsyourskill/parser

Open your browser and goto http://localhost:5000/upload
or 
Parser engine server http://parserapi.itsyourskills.com

## User Login

#### 1. Add user

```
POST /user
```

##### Request Payload

| key      | value      |
| -------- | ---------- |
| email    | <email>    |
| password | <password> |


##### Response Payload
###### Successfully created:
```
{
    "msg": "user created successfully"
}
```
###### if email already existing:
```
{
    "msg": "user already exist"
}
```
#### 2. Activate
```
POST /activate
```

##### Request Payload

| key   | value   |
| ----- | ------- |
| email | <email> |

##### Response Payload
###### Successfully activated:
```
{
    "msg": "Access successfuly activated"
}
```
###### if invalid user:

```
{
    "msg": "Invalid mail"
}
```

#### 3. Login
```
POST /login
```
##### Request Payload

| key      | value      |
| -------- | ---------- |
| email    | <email>    |
| password | <password> |


##### Response Payload
###### Login Success:
```
{
    "access_token": <access_token>,
    "refresh_token": <refresh_token>
}
```
###### Login Failed:
```
{
    "msg": "Invalid user name or password"
}
```
#### 4. Refresh 

```
POST /refresh
```

##### Request Header
```
Content-Type:application/json
Authorization:Bearer <refresh_token>
```
##### Request Payload
| key   | value   |
| ----- | ------- |
| email | <email> |
##### Response Payload
###### Success:
```
{
    "access_token":<access_token>
}
```
#### 5. Revoke 

```
PUT /revoke
```

##### Request Revoke
```
{
    "email":<emailid>
}
```
##### Request Header
```
Content-Type:application/json
Authorization:Bearer <access_token>
```
##### Response Revoke
```
{
    "msg": "Access successfuly revoked"
}
```


## Single upload

```
POST /upload
```
##### Request Header
```
Content-Type:application/json
Authorization:Bearer <access_token>
```
##### Html input
```
<input type="hidden" name="option" value="html" />
```
To get html response
##### Request Payload
| key  | value         |
| ---- | ------------- |
| file | <select file> |
 
###### Only .pdf, .docx, .doc, .txt, .rtf accepted
##### Response 
```
{
    "email": <value>,
    "fs": <value>,
    "html_format": <html_response>,
    "skills": [
        {
            "ancestor_ids": <value>,
            "hash_id": <value>,
            "is_discrete": <value>,
            "skill_name": <value>
        },
    ]
}
```
###### Where, fs is size of single file.  


## Multi uploads
```
POST /multi-upload
```
##### Request Header
```
Content-Type:application/json
Authorization:Bearer <access_token>
```
##### Request Payload
| key  | value         |
| ---- | ------------- |
| file | <select file> |

###### Only .pdf, .docx, .doc, .txt, .rtf(rtf takes more than 3 min to process) are accepted

##### Response 
```
{
    "<status_id>"
}
```
## Multi uploads
```
POST /status/<status_id>
```
##### Request Header
```
Content-Type:application/json
Authorization:Bearer <access_token>
```
##### Response

##### If 0 out of 0 :
```
{
  "current_status": "0 ...Please wait", 
  "filestatus": "Please wait for a min"
}
```
##### More than 1 file:
```
{"current_status": "<No.of files parser> of <Totall number of lines> done", "filestatus": "<file_name>"}
```
