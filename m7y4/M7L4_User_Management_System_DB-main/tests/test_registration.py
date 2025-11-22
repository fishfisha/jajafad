import pytest
import sqlite3
import os
from registration.registration import create_db, add_user, authenticate_user, display_users

@pytest.fixture(scope="module")
def setup_database():
    """Фикстура для настройки базы данных перед тестами и её очистки после."""
    create_db()
    yield
    try:
        os.remove('users.db')
    except PermissionError:
        pass

@pytest.fixture
def connection():
    """Фикстура для получения соединения с базой данных и его закрытия после теста."""
    conn = sqlite3.connect('users.db')
    yield conn
    conn.close()

def test_create_db(setup_database, connection):
    """Тест создания базы данных и таблицы пользователей."""
    cursor = connection.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users';")
    table_exists = cursor.fetchone()
    assert table_exists, "таблица 'users' была создана"

def test_add_new_user(setup_database, connection):
    """Тест добавления нового пользователя."""
    add_user('testuser', 'testuser@example.com', 'password123')
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM users WHERE username='testuser';")
    user = cursor.fetchone()
    assert user, "пользователь добавлен!!"

def test_add_existing_user(setup_database, connection):
    """Тест добавления пользователя с существующим логином"""
    add_user('existinguser', 'existing@example.com', 'password123')
    with pytest.raises(sqlite3.IntegrityError):  
        add_user('existinguser', 'another@example.com', 'anotherpassword')

def test_successful_authentication(setup_database, connection):
    """Тест успешной аутентификации пользователя"""
    add_user('authuser', 'auth@example.com', 'securepass')
    user = authenticate_user('authuser', 'securepass')
    assert user is not None, "аутентификация пройдена"
    assert user[1] == 'authuser'

def test_authentication_nonexistent_user(setup_database, connection):
    """Тест аутентификации несуществующего пользователя."""
    user = authenticate_user('nonexistent', 'anypassword')
    assert user is None, "привет, ты не существуешь и т.д."

def test_incorrect_password_authentication(setup_database, connection):
    """Тест аутентификации пользователя с неправильным паролем"""
    add_user('wrongpassuser', 'wrongpass@example.com', 'correctpass')
    user = authenticate_user('wrongpassuser', 'incorrectpass')
    assert user is None, "ты не прошел аутентификацию"

def test_display_users(setup_database, connection):    
    """Тест отображения списка пользователей"""
    add_user('user1', 'user1@example.com', 'pass1')
    add_user('user2', 'user2@example.com', 'pass2')
    users = display_users()
    assert len(users) >= 2, "отображается 2 пользователя"
    usernames = [user[1] for user in users]
    assert 'user1' in usernames
    assert 'user2' in usernames
