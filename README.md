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
- Obsługa oceniania przez wielu użytkowników (domyślnie `default_user`) z blokadą ponownej oceny tej samej pozycji przez tego samego użytkownika.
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
- [tests/test_services.py](tests/test_services.py) – 14 unikalnych testów jednostkowych w ścisłej konwencji AAA (Arrange-Act-Assert) badających logikę domenową w izolacji od dysku (`unittest.mock`).
- [tests/test_routes.py](tests/test_routes.py) – 14 międzywarstwowych testów integracyjnych w ścisłej konwencji AAA (bez mocków) badających współpracę REST API, widoków HTML (Jinja2), serwisu oraz fizycznego pliku tymczasowego JSON z użyciem `test_client()`.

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
| TC001 | Dodanie nowego filmu z poprawnymi danymi | Uruchomiona aplikacja, otwarta strona główna `/` | 1. Kliknij przycisk "Add media".<br>2. Wpisz tytuł "Matrix".<br>3. Wybierz typ "Movie".<br>4. Kliknij "Add Media". | Pozycja zostaje utworzona, następuje przekierowanie do `/media/<id>` i wyświetla się komunikat sukcesu. |
| TC002 | Próba dodania pozycji z pustym polem tytułu | Otwarty formularz dodawania `/media/add` | 1. Pozostaw pole tytułu puste.<br>2. Wybierz typ "Game".<br>3. Kliknij "Add Media". | Przeglądarka blokuje wysłanie formularza (walidacja HTML5 `required`) i nie tworzy nowej pozycji. |
| TC003 | Anulowanie dodawania pozycji przyciskiem "Cancel" | Otwarty formularz dodawania `/media/add` | 1. Wpisz tytuł "Tymczasowy".<br>2. Wybierz typ "Book".<br>3. Kliknij przycisk "Cancel". | Następuje powrót na stronę główną `/`, a pozycja "Tymczasowy" nie pojawia się na liście. |
| TC004 | Wyświetlanie statusu "Brak ocen" dla nowej pozycji bez ocen | Dodano nową pozycję bez żadnych ocen | 1. Przejdź do strony głównej `/`.<br>2. Odszukaj nowo dodany element w tabeli. | W kolumnie "Average Rating" widnieje napis "Brak ocen". |
| TC005 | Wystawienie pierwszej oceny przez domyślnego użytkownika | Istnieje nieoceniona pozycja o ID 1, otwarta strona `/media/1` | 1. Pozostaw w polu "Username" wartość `default_user`.<br>2. Wpisz ocenę "8".<br>3. Kliknij "Submit Rating". | Wyświetla się komunikat sukcesu, a średnia aktualizuje się do `8.0 / 10 (Total ratings: 1)`. |
| TC006 | Blokada ponownej oceny tej samej pozycji przez tego samego użytkownika | Użytkownik `default_user` ocenił już pozycję ID 1 | 1. Na stronie `/media/1` pozostaw `default_user`.<br>2. Wpisz ocenę "9".<br>3. Kliknij "Submit Rating". | Wyświetla się komunikat błędu o wcześniejszej ocenie przez tego użytkownika, a średnia pozostaje bez zmian. |
| TC007 | Ocenienie pozycji przez drugiego użytkownika i przeliczenie średniej | Pozycja ID 1 ma ocenę `8` wystawioną przez `default_user` | 1. Na stronie `/media/1` zmień pole "Username" na `anna`.<br>2. Wpisz ocenę "10".<br>3. Kliknij "Submit Rating". | Wyświetla się komunikat sukcesu, średnia aktualizuje się do `9.0 / 10 (Total ratings: 2)`, a historia ocen pokazuje `8, 10`. |
| TC008 | Próba wprowadzenia oceny spoza dopuszczalnego zakresu 1–10 | Otwarta strona szczegółów `/media/1` | 1. Wpisz w polu "Your Score" wartość "15".<br>2. Kliknij "Submit Rating". | Pole numeryczne blokuje wysłanie wartości spoza zakresu 1–10 i nie zmienia średniej. |
| TC009 | Filtrowanie katalogu według wybranej kategorii ("Movies") | W bazie znajdują się filmy oraz gry | 1. Na stronie głównej `/` kliknij przycisk filtra "Movies". | W tabeli widoczne są wyłącznie pozycje z odznaką `MOVIE`, a pozostałe kategorie są ukryte. |
| TC010 | Wyświetlenie komunikatu o braku wyników dla pustej kategorii filtra ("Books") | W bazie nie ma żadnej pozycji typu `BOOK` | 1. Na stronie głównej `/` kliknij przycisk filtra "Books". | Tabela jest ukryta, a na ekranie wyświetla się komunikat `No media items found. Click "Add media" to create one.`. |
| TC011 | Resetowanie aktywnego filtra kategorii przyciskiem "All" | Na stronie głównej `/` aktywny jest filtr "Movies" | 1. Kliknij przycisk filtra "All". | Do tabeli wracają wszystkie pozycje z katalogu niezależnie od ich kategorii. |
| TC012 | Przejście do szczegółów pozycji przyciskiem "View" i powrót przyciskiem "Back to List" | Na stronie głównej `/` istnieje co najmniej jedna pozycja | 1. Kliknij przycisk "View" przy wybranej pozycji.<br>2. Na stronie szczegółów kliknij "Back to List". | Pierwsze kliknięcie otwiera `/media/<id>` ze szczegółami pozycji, a drugie przywraca widok katalogu `/`. |
| TC013 | Obsługa błędu 404 dla nieistniejącej pozycji w adresie URL | Otwarta przeglądarka z uruchomioną aplikacją | 1. Wpisz w pasku adresu URL `/media/99999` i zatwierdź Enter. | Aplikacja zwraca odpowiedź błędu HTTP 404 (Not Found). |
| TC014 | Weryfikacja czytelności i kontrastu interfejsu w motywie ciemnym | Uruchomiona aplikacja w przeglądarce | 1. Przełącz motyw systemu/przeglądarki na ciemny.<br>2. Odśwież stronę główną `/` oraz stronę szczegółów `/media/1`. | Tło zmienia się na ciemne, a tytuły, linki, pole ID, średnia oraz formularze pozostają w pełni czytelne. |

# Technologie użyte w projekcie
- **Python 3.11+** – główny język programowania projektu.
- **Flask 3.0+** – mikro-framework webowy (obsługa routingu, fabryka aplikacji, blueprints, obsługa błędów HTTP).
- **Jinja2** – silnik szablonów HTML.
- **HTML5 & CSS3** – struktura i responsywna warstwa wizualna z obsługą `@media (prefers-color-scheme: dark)`.
- **Pytest 8.0+** – framework do zautomatyzowanego testowania aplikacji.
- **unittest.mock** – biblioteka standardowa Pythona do izolacji testów jednostkowych serwisu.
- **JSON (moduł `json`, `tempfile`, `os`)** – mechanizm bezpiecznego i atomowego składowania danych w pliku.
