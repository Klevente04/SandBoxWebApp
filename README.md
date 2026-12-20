# SandBox Webalkalmazás (Full-Stack Project Hub)

Ez a projekt egy közös keretrendszer (sandbox), amely több kisebb, egymástól független webes projektet és kísérletet fog össze egyetlen egységes felületen. Az alkalmazás egy központi **Kezdőlapról** indul, ahonnan a különböző modulok elérhetők, és beépített többnyelvű (magyar / angol) támogatással rendelkezik.

## Használt Technológiák
* **Frontend:** Vue 3, Vue Router, Vue I18n, Axios, PrimeIcons, HTML, CSS, JavaScript
* **Backend:** Java 21, Spring Boot, Spring Data JPA, Hibernate
* **Adatbázis:** MySQL
* **Architektúra:** RESTful API

## Projektek / Modulok
* **Kezdőlap (Home Page):** Központi választófelület a modulok közötti navigációhoz, lebegő navigációs és nyelvváltó gombokkal.
* **Telefonkönyv (CRUD):** Az első elkészült modul, amely egy teljes körű CRUD-alapú ügyfélkezelő (listázás, valós idejű keresés, hozzáadás, módosítás, törlés, validáció és `.vcf` vCard export).
* **További modulok:** Folyamatban (pl. PDF anonimizáló, 2D AI autó evolúció szimuláció).

## Képek
### Kezdőlap (Home Page)
<img src="./screenshots/home.png" height="300" alt="A kezdőlap felülete">

### Telefonkönyv modul
<img src="./screenshots/phonebook.png" height="300" alt="A telefonkönyv felülete">

---
# Futtatás

**Előfeltételek:** Java 21 telepítve a gépen.

## Adatbázis Beállítása (Kötelező lépés minden módszerhez!)

Mielőtt bármilyen módon elindítaná az alkalmazást, a számítógépen futnia kell egy MySQL szervernek.

1. Indítson el egy helyi MySQL szervert (pl. XAMPP, WAMP, vagy natív MySQL).
2. Nyissa meg a phpMyAdmin-t.
3. Hozzon létre egy teljesen üres adatbázist **`phonebook_db`** néven.
4. A táblákat (`contacts`) a Spring Boot automatikusan létrehozza a legelső indításkor.

---

## 1. Opció: Egyszerű futtatás

Ha csak használni vagy tesztelni szeretné az alkalmazást fejlesztés nélkül, töltse le a kész csomagot a **Releases** fülről.

1. Töltse le a legújabb verziójú `.jar` fájlt a GitHub *Releases* szekciójából.
2. Nyisson meg egy parancssort (CMD vagy Terminál) abban a mappában, ahova letöltötte.
3. Futtassa a következő parancsot:
```bash   
java -jar phonebook-0.0.1-SNAPSHOT.jar
```
4. Nyissa meg a böngészőt, és navigáljon a `http://localhost:8080` címre.

## 2. Opció: Fejlesztői Környezet (Kódoláshoz és módosításhoz)

Ha szeretné módosítani a kódot, a Frontend-et és a Backend-et külön-külön kell futtatnia, hogy élvezhesse az élő frissítés (Hot-Reload) előnyeit.

### Backend (Spring Boot) indítása
1. Nyissa meg a projektet egy Java IDE-ben (pl. IntelliJ IDEA, VS Code, Eclipse).
2. Ellenőrizze az `application.properties` tartalmát.
3. Indítsa el a projektet az IDE-ből, vagy parancssorból:
```bash
.\mvnw spring-boot:run
```
2. Telep
4. A szerver a `8080`-as porton indul el.

### Frontend (Vue.js) indítása
1. Nyisson egy új terminált, és lépjen be a `vue-project` mappába:
```bash
cd vue-project
```
2. Telepítse a szükséges csomagokat:
```bash
npm install
```
3. Indítsa el a fejlesztői szervert:
```bash
npm run dev
```
4. A valós idejű kinézet alapméretezett formáját a `5173`-as porton érheti el.