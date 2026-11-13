import os,requests,pyodbc
base=os.environ['SF_BASE_URL'].rstrip('/')
token=os.environ['SF_ACCESS_TOKEN']
conn=os.environ['SQLSERVER_CONNECTION_STRING']
query='SELECT Id,Name,Customer_Name__c,Customer_Email__c,Category__c,Description__c,Status__c,Assigned_Queue__c,SLA_Deadline__c,SLA_Breached__c,CreatedDate FROM Complaint__c'
resp=requests.get(base+'/services/data/v60.0/query',params={'q':query},headers={'Authorization':'Bearer '+token},timeout=30);resp.raise_for_status()
rows=resp.json()['records']
with pyodbc.connect(conn) as db:
 cur=db.cursor()
 for r in rows:
  cur.execute('UPDATE dbo.Complaints SET ComplaintNumber=?,CustomerName=?,CustomerEmail=?,Category=?,Description=?,Status=?,AssignedQueue=?,SlaDeadline=?,SlaBreached=?,CreatedAt=? WHERE SalesforceId=?',r.get('Name'),r.get('Customer_Name__c'),r.get('Customer_Email__c'),r.get('Category__c'),r.get('Description__c'),r.get('Status__c'),r.get('Assigned_Queue__c'),r.get('SLA_Deadline__c'),bool(r.get('SLA_Breached__c')),r.get('CreatedDate'),r['Id'])
  if cur.rowcount==0:cur.execute('INSERT INTO dbo.Complaints(SalesforceId,ComplaintNumber,CustomerName,CustomerEmail,Category,Description,Status,AssignedQueue,SlaDeadline,SlaBreached,CreatedAt) VALUES(?,?,?,?,?,?,?,?,?,?,?)',r['Id'],r.get('Name'),r.get('Customer_Name__c'),r.get('Customer_Email__c'),r.get('Category__c'),r.get('Description__c'),r.get('Status__c'),r.get('Assigned_Queue__c'),r.get('SLA_Deadline__c'),bool(r.get('SLA_Breached__c')),r.get('CreatedDate'))
 db.commit()
print('Synced',len(rows),'complaints')
