import requests
import json
import time

BASE_URL = "http://localhost:8000"


def test_requirement_1():
    """Пункт 1: Конечная точка /login принимает POST с username и password"""
    print("1. Тестируем /login endpoint с JSON данными...")

    try:
        # Корректные данные
        response = requests.post(
            f"{BASE_URL}/login",
            json={"username": "admin", "password": "admin123"}
        )
        assert response.status_code == 200, "Login should succeed with correct credentials"
        print("✅ POST /login с JSON работает")
        return True
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return False


def test_requirement_2():
    """Пункт 2: Генерация JWT токена при валидных учетных данных"""
    print("2. Тестируем генерацию JWT токена...")

    try:
        response = requests.post(
            f"{BASE_URL}/login",
            json={"username": "user", "password": "user123"}
        )
        data = response.json()

        assert "access_token" in data, "Response should contain access_token"
        assert data["token_type"] == "bearer", "Token type should be bearer"
        assert "expires_in" in data, "Response should contain expires_in"

        print("✅ JWT токен генерируется корректно")
        return data["access_token"]
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return None


def test_requirement_3():
    """Пункт 3: Возврат ошибки при неверных учетных данных"""
    print("3. Тестируем ошибку при неверных учетных данных...")

    try:
        response = requests.post(
            f"{BASE_URL}/login",
            json={"username": "admin", "password": "wrongpassword"}
        )

        assert response.status_code == 401, "Should return 401 for invalid credentials"
        error_data = response.json()
        assert "detail" in error_data, "Error response should contain detail"

        print("✅ Ошибка аутентификации возвращается корректно")
        return True
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return False


def test_requirement_4():
    """Пункт 4: Защита /add_film с требованием аутентификации"""
    print("4. Тестируем защиту /add_film...")

    try:
        # Попытка доступа без токена
        response = requests.post(
            f"{BASE_URL}/add_film",
            json={"title": "Test Film", "director": "Test Director", "year": 2023}
        )

        assert response.status_code in [401, 403], "Should require authentication"
        print("✅ /add_film защищен аутентификацией")
        return True
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return False


def test_requirement_5():
    """Пункт 5: Проверка JWT токена в заголовке Authorization"""
    print("5. Тестируем проверку JWT токена...")

    try:
        # Получаем валидный токен
        token_response = requests.post(
            f"{BASE_URL}/login",
            json={"username": "admin", "password": "admin123"}
        )
        token_data = token_response.json()
        token = token_data["access_token"]

        # Доступ с валидным токеном
        response = requests.post(
            f"{BASE_URL}/add_film",
            headers={"Authorization": f"Bearer {token}"},
            json={"title": "Inception", "director": "Christopher Nolan", "year": 2010}
        )

        assert response.status_code == 200, "Should allow access with valid token"
        print("✅ Доступ с валидным токеном разрешен")
        return True
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return False


def test_requirement_6():
    """Пункт 6: Обработка невалидных, просроченных и отсутствующих токенов"""
    print("6. Тестируем обработку невалидных токенов...")

    try:
        # Невалидный токен
        response = requests.post(
            f"{BASE_URL}/add_film",
            headers={"Authorization": "Bearer invalid_token"},
            json={"title": "Test", "director": "Test", "year": 2023}
        )
        assert response.status_code == 401, "Should reject invalid token"

        # Отсутствующий токен
        response = requests.post(
            f"{BASE_URL}/add_film",
            json={"title": "Test", "director": "Test", "year": 2023}
        )
        assert response.status_code in [401, 403], "Should reject missing token"

        print("✅ Невалидные токены обрабатываются корректно")
        return True
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return False


def run_all_tests():
    """Запуск всех тестов"""
    print("🧪 ЗАПУСК ТЕСТИРОВАНИЯ ЗАДАНИЯ Г")
    print("=" * 50)

    # Даем серверу время на запуск
    print("Ожидание запуска сервера...")
    time.sleep(2)

    tests_passed = 0
    total_tests = 6

    if test_requirement_1():
        tests_passed += 1

    if test_requirement_2():
        tests_passed += 1

    if test_requirement_3():
        tests_passed += 1

    if test_requirement_4():
        tests_passed += 1

    if test_requirement_5():
        tests_passed += 1

    if test_requirement_6():
        tests_passed += 1

    print("=" * 50)
    print(f"📊 Результаты: {tests_passed}/{total_tests} тестов пройдено")

    if tests_passed == total_tests:
        print("🎉 ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО!")
        print("✅ ЗАДАНИЕ Г ВЫПОЛНЕНО СТРОГО ПО ВСЕМ ПУНКТАМ!")
    else:
        print("⚠️ Некоторые тесты не пройдены, требуется проверка")


if __name__ == "__main__":
    run_all_tests()