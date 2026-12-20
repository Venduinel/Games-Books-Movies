# Nazwa kursu
Testowanie i Jakość Oprogramowania

# Autor
Jan (GitHub: [@Venduinel](https://github.com/Venduinel))

# Temat projektu
Aplikacja do oceniania filmów, gier i książek

# Opis projektu
Aplikacja internetowa umożliwiająca katalogowanie oraz ocenianie filmów, gier wideo oraz książek. 

Główne funkcjonalności systemu:
- Dodawanie nowych pozycji z określeniem tytułu oraz typu (`MOVIE`, `GAME`, `BOOK`).
- Przeglądanie katalogu z możliwością filtrowania po typie medium.
- Ocenianie pozycji w skali całkowitej od 1 do 10.
- Blokada ponownej oceny tej samej pozycji przez tego samego użytkownika (`default_user`).
- Automatyczne wyliczanie średniej arytmetycznej ocen (z obsługą braku ocen).
- Bezpieczny, atomowy zapis danych w formacie JSON (zapewniający spójność danych poprzez pliki tymczasowe i `os.replace`).
- Interfejs użytkownika w Jinja2 i estetycznym arkuszu stylów CSS (wspierającym jasny i ciemny motyw systemu).
- Pełne REST API zwracające dane w formacie JSON z odpowiednimi kodami statusu HTTP (200, 201, 400, 404, 409).

# Uruchomienie projektu
1. Sklonuj repozytorium lub przejdź do katalogu projektu:
   ```bash
   cd Games-Books-Movies
   ```

2. Utwórz i aktywuj środowisko wirtualne:
   - Na systemie Windows (PowerShell):
     ```powershell
     python -m venv .venv
     .venv\Scripts\activate
     ```
   - Na systemie Linux / macOS:
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. Zainstaluj wymagane pakiety:
   ```bash
   pip install -r requirements.txt
   ```

4. Uruchom aplikację:
   ```bash
   python run.py
   ```

5. Aplikacja dostępna jest w przeglądarce pod adresem:
   [http://127.0.0.1:5000](http://127.0.0.1:5000)

# Testy
Projekt zawiera kompletny zestaw 28 automatycznych testów (14 jednostkowych oraz 14 integracyjnych) napisanych z użyciem biblioteki `pytest`.

Pliki z testami:
- [tests/test_services.py](tests/test_services.py) – 14 testów jednostkowych w konwencji AAA (Arrange-Act-Assert) z mockowaniem warstwy zapisu danych (`unittest.mock`).
- [tests/test_routes.py](tests/test_routes.py) – 14 testów integracyjnych badających endpointy HTTP oraz widoki UI z użyciem `test_client()` i izolowanych plików tymczasowych JSON.

Uruchomienie wszystkich testów:
```bash
pytest -v
```

Uruchomienie wyłącznie testów jednostkowych:
```bash
pytest tests/test_services.py -v
```

Uruchomienie wyłącznie testów integracyjnych:
```bash
pytest tests/test_routes.py -v
```

# Dokumentacja API

| Metoda | Ścieżka | Opis | Przykładowa odpowiedź |
|---|---|---|---|
| `POST` | `/api/media` | Tworzy nową pozycję multimedialną. Wymaga podania niepustego `title` oraz dozwolonego `type` (`MOVIE`, `GAME`, `BOOK`). | `201 Created`<br>`{"id": 1, "title": "Incepcja", "type": "MOVIE", "ratings": []}` |
| `GET` | `/api/media` | Zwraca listę wszystkich pozycji. Obsługuje opcjonalny parametr zapytania filtrujący po typie: `?type=MOVIE`, `?type=GAME`, `?type=BOOK`. | `200 OK`<br>`[{"id": 1, "title": "Incepcja", "type": "MOVIE", "ratings": [9]}]` |
| `GET` | `/api/media/<id>` | Zwraca szczegółowe dane pojedynczej pozycji o podanym identyfikatorze `id`. Zwraca kod 404 w przypadku braku pozycji. | `200 OK`<br>`{"id": 1, "title": "Incepcja", "type": "MOVIE", "ratings": [9]}` |
| `POST` | `/api/media/<id>/ratings` | Dodaje ocenę użytkownika (pole `score` w zakresie 1–10, opcjonalne pole `user_id`, domyślnie `'default_user'`). Zwraca 400 przy błędnej wartości, 409 przy próbie ponownej oceny przez tego samego użytkownika. | `201 Created`<br>`{"id": 1, "title": "Incepcja", "type": "MOVIE", "ratings": [9]}` |
| `GET` | `/api/media/<id>/average` | Zwraca wyliczoną średnią ocen dla danej pozycji (`null` przy braku ocen). Zwraca 404 w przypadku braku pozycji. | `200 OK`<br>`{"average": 9.0}` |

# Przypadki testowe dla testera manualnego (TestCase)

| ID | Tytuł | Warunki początkowe | Kroki testowe | Oczekiwany rezultat |
|---|---|---|---|---|
| TC001 | Dodanie nowego filmu z poprawnymi danymi | Uruchomiona aplikacja, otwarta strona główna `/` | 1. Kliknij przycisk "Add media".<br>2. Wpisz tytuł "Matrix".<br>3. Wybierz typ "Movie".<br>4. Kliknij "Add Media". | Pozycja zostaje utworzona, następuje przekierowanie do `/media/<id>`, wyświetla się komunikat sukcesu. |
| TC002 | Próba dodania pozycji bez tytułu | Otwarty formularz dodawania `/media/add` | 1. Pozostaw pole tytułu puste.<br>2. Wybierz typ "Game".<br>3. Kliknij "Add Media". | Formularz blokuje wysłanie (walidacja HTML5) lub zwraca błąd 400 z komunikatem o wymaganym tytule. |
| TC003 | Dodanie pierwszej oceny dla filmu | Istnieje pozycja o ID 1 bez ocen, otwarta strona `/media/1` | 1. W sekcji "Rate this media" wprowadź wartość "8".<br>2. Kliknij "Submit Rating". | Ocena zostaje dodana, komunikat o sukcesie, średnia aktualizuje się do 8.0. |
| TC004 | Próba ponownego ocenienia tej samej pozycji | Użytkownik ocenił pozycję ID 1 w kroku TC003 | 1. Na stronie `/media/1` wprowadź ocenę "9".<br>2. Kliknij "Submit Rating". | Wyświetla się komunikat błędu informujący, że użytkownik już ocenił tę pozycję. Średnia nie ulega zmianie. |
| TC005 | Próba wprowadzenia oceny spoza dopuszczalnego zakresu (np. 15) | Otwarta strona `/media/1` | 1. Wpisz ocenę "15".<br>2. Kliknij "Submit Rating". | Pole numeryczne blokuje wartość lub aplikacja wyświetla komunikat o wymaganym zakresie 1–10. |
| TC006 | Wyświetlanie statusu braku ocen | Utworzona nowa pozycja bez ocen | 1. Przejdź do strony głównej `/`.<br>2. Znajdź nowo dodany element. | W kolumnie "Average Rating" wyświetla się napis "Brak ocen". |
| TC007 | Filtrowanie listy mediów po typie "Movies" | W bazie znajdują się filmy, gry oraz książki | 1. Na stronie głównej kliknij filtr "Movies". | Na liście widoczne są wyłącznie pozycje o typie "MOVIE". Liczba elementów odpowiada liczbie dodanych filmów. |
| TC008 | Filtrowanie listy mediów po typie "Games" | W bazie znajdują się filmy, gry oraz książki | 1. Na stronie głównej kliknij filtr "Games". | Na liście widoczne są wyłącznie gry ("GAME"). Pozycje filmowe i książkowe są ukryte. |
| TC009 | Wyświetlenie szczegółów nieistniejącej pozycji | Otwarta przeglądarka | 1. Wpisz w pasek adresu URL `/media/99999`. | Serwer zwraca stronę błędu 404 (Not Found). |
| TC010 | Weryfikacja działania motywu ciemnego | Uruchomiona aplikacja w przeglądarce | 1. Zmień preferencję motywu w systemie/przeglądarce na ciemny.<br>2. Odśwież stronę `/`. | Aplikacja renderuje się w ciemnej kolorystyce, a teksty i linki pozostają w pełni czytelne i kontrastowe. |

# Technologie użyte w projekcie
- **Python 3.11+** – główny język programowania projektu.
- **Flask 3.0+** – mikro-framework webowy (obsługa routingu, fabryka aplikacji, blueprints, obsługa błędów HTTP).
- **Jinja2** – silnik szablonów HTML.
- **HTML5 & CSS3** – struktura i responsywna warstwa wizualna z obsługą `@media (prefers-color-scheme: dark)`.
- **Pytest 8.0+** – framework do zautomatyzowanego testowania aplikacji.
- **unittest.mock** – biblioteka standardowa Pythona do izolacji testów jednostkowych serwisu.
- **JSON (moduł `json`, `tempfile`, `os`)** – mechanizm bezpiecznego i atomowego składowania danych w pliku.
