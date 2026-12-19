-- CREATE TABLE vacancies (
-- 	id INTEGER PRIMARY KEY,
-- 	vacancy_id INTEGER NOT NULL UNIQUE,
-- 	vacancy_name TEXT NOT NULL,
-- 	url TEXT NOT NULL,
-- 	company_name TEXT NOT NULL,
-- 	rating NUMERIC,
-- 	location TEXT,
-- 	experience TEXT,
-- 	salary_from NUMERIC,
-- 	salary_to NUMERIC
-- );
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS vacancies ( 
	id INTEGER PRIMARY KEY, 
	title TEXT, 
	url TEXT,
	employer_id INTEGER,
	area TEXT,
	experience TEXT,
	rating NUMERIC(2, 1),
	salary_from INTEGER,
	salary_to INTEGER,
	currency TEXT,
	details_loaded INTEGER NOT NULL DEFAULT 0,
	published_at DATE,
	collected_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
	FOREIGN KEY (employer_id) REFERENCES employers (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS employers (
	id INTEGER PRIMARY KEY,
	name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS searches (
	id INTEGER PRIMARY KEY AUTOINCREMENT,
	query TEXT NOT NULL,
	total_found INTEGER,
	area INTEGER,
	started_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS search_vacancy (
	search_id INTEGER NOT NULL,
	vacancy_id INTEGER NOT NULL,
	PRIMARY KEY (search_id, vacancy_id),
	FOREIGN KEY (search_id) REFERENCES searches (id) ON DELETE CASCADE,
	FOREIGN KEY (vacancy_id) REFERENCES vacancies (id) ON DELETE CASCADE

);

CREATE TABLE IF NOT EXISTS skills (
	id INTEGER PRIMARY KEY,
	name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS vacancy_skills (
	vacancy_id INTEGER NOT NULL,
	skill_id INTEGER NOT NULL,
	PRIMARY KEY (vacancy_id, skill_id),
	FOREIGN KEY (vacancy_id) REFERENCES vacancies (id) ON DELETE CASCADE,
	FOREIGN KEY (skill_id) REFERENCES skills (id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_vacs_area ON vacancies(area);
CREATE INDEX IF NOT EXISTS idx_skills_id ON vacancy_skills(skill_id);