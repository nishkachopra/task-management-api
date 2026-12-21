from fastapi.testclient import TestClient
from myapi import app
import pytest
from config import session
from dbmodels import User
client=TestClient(app)
@pytest.fixture
def test_user():
    user_data={'username':'test123','email':'test123@mail.com','password':'pwd123'}
    db=session()
    user=db.query(User).filter(User.username=='test123').first()
    if user:
        db.delete(user)
        db.commit()
    db.close()
    yield user_data
    db=session()
    user=db.query(User).filter(User.username=='test123').first()
    if user:
        db.delete(user)
        db.commit()
    db.close()
def test_register(test_user):
    response=client.post('/register',json=test_user)
    assert response.status_code==200
def test_invalid_login(test_user):
    client.post('/register',json=test_user)
    response=client.post('/login',data={'username':test_user['username'],'password':'wrongpwd'})
    assert response.status_code==401
def test_profile_without_token():
    response=client.get('/profile')
    assert response.status_code==401
def test_profile_with_token(test_user):
    client.post('/register',json=test_user)
    login_response=client.post('/login',data={'username':test_user['username'],'password':test_user['password']})
    token=login_response.json()['access_token']
    response=client.get('/profile',headers={'Authorization':f"Bearer {token}"})
    assert response.status_code==200
def test_create_task(test_user):
    client.post('/register',json=test_user)
    login_response=client.post('/login',data={'username':test_user['username'],'password':test_user['password']})
    token=login_response.json()['access_token']
    response=client.post('/tasks',json={'title':'com','description':'learn','priority':'high','status':'pending'},headers={'Authorization':f"Bearer {token}"})
    assert response.status_code==200
def test_get_tasks(test_user):
    client.post('/register',json=test_user)
    login_response=client.post('/login',data={'username':test_user['username'],'password':test_user['password']})
    token=login_response.json()['access_token']
    client.post('/tasks',json={'title':'com','description':'learn','priority':'high','status':'pending'},headers={'Authorization':f"Bearer {token}"})
    response=client.get('/tasks',headers={'Authorization':f"Bearer {token}"})
    assert response.status_code==200
    assert len(response.json())>=1
def test_update_task(test_user):
    client.post('/register',json=test_user)
    login_response=client.post('/login',data={'username':test_user['username'],'password':test_user['password']})
    token=login_response.json()['access_token']
    task_response=client.post('/tasks',json={'title':'com','description':'learn','priority':'high','status':'pending'},headers={'Authorization':f"Bearer {token}"})
    task_id=task_response.json()['id']
    response=client.patch(f"/tasks/{task_id}",json={'title':'Updated task','status':'completed'},headers={'Authorization':f"Bearer {token}"})
    assert response.status_code==200
    assert response.json()['title']=='Updated task'
    assert response.json()['status']=='completed'
def test_delete_task(test_user):
    client.post('/register',json=test_user)
    login_response=client.post('/login',data={'username':test_user['username'],'password':test_user['password']})
    token=login_response.json()['access_token']
    task_response=client.post('/tasks',json={'title':'com','description':'learn','priority':'high','status':'pending'},headers={'Authorization':f"Bearer {token}"})
    task_id=task_response.json()['id']
    response=client.delete(f"/tasks/{task_id}",headers={'Authorization':f"Bearer {token}"})
    assert response.status_code==200
def test_non_admin_access(test_user):
    client.post('/register',json=test_user)
    login_response=client.post('/login',data={'username':test_user['username'],'password':test_user['password']})
    token=login_response.json()['access_token']
    response=client.get('/admin/users',headers={'Authorization':f"Bearer {token}"})
    assert response.status_code==403
def test_task_ownership(test_user):
    client.post('/register',json=test_user)
    login_response=client.post('/login',data={'username':test_user['username'],'password':test_user['password']})
    token=login_response.json()['access_token']
    task=client.post('/tasks',json={'title':'com','description':'learn','priority':'high','status':'pending'},headers={'Authorization':f"Bearer {token}"})
    task_id=task.json()['id']
    client.post('/register',json={
        'username':'seconduser123',
        'email':'second@mail.com',
        'password':'abcde'
    })
    login2=client.post('/login',data={'username':'seconduser123','password':'abcde'})
    token2=login2.json()['access_token']
    response=client.get(f"/tasks/{task_id}",headers={'Authorization':f"Bearer {token2}"})
    assert response.status_code==404
def test_taskid(test_user):
    client.post('/register',json=test_user)
    login_response=client.post('/login',data={'username':test_user['username'],'password':test_user['password']})
    token=login_response.json()['access_token']
    response=client.get('/tasks/999999',headers={'Authorization':f"Bearer {token}"})
    assert response.status_code==404