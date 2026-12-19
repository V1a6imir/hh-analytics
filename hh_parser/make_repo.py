class VacancyRepository:
	"""
	Класс репозитория базы данных. Нужен для сохранения и изменения данных в таблице,
	а также реализует вспомогательные запросы для получения информации по таблице
	"""

	def __init__(self, conn):
		self.conn = conn


	def save_vacancies(self, vacs: list):

		list_vacs = [(vac.id, vac.title, vac.url, vac.employer_id, vac.area, vac.experience, vac.rating) for vac in vacs]
		
		cur = self.conn.cursor()

		cur.executemany(
			"""
			INSERT INTO vacancies (
				id,
				title,
				url,
				employer_id,
				area,
				experience,
				rating
			) VALUES (?, ?, ?, ?, ?, ?, ?)
			ON CONFLICT(id) DO UPDATE SET
				title = excluded.title,
				url = excluded.url,
				employer_id = excluded.employer_id,
				area = excluded.area,
				experience = excluded.experience,
				rating = excluded.rating
			""",
			list_vacs
		)

	def save_employers(self, vacs: list):

		employer_info = [(vac.employer_id, vac.employer) for vac in vacs]

		cur = self.conn.cursor()
		cur.executemany(
			"""
			INSERT INTO employers (
				id,
				name
			) VALUES(?, ?)
			ON CONFLICT(id) DO UPDATE SET
				id = excluded.id,
				name = excluded.name
			""",
			employer_info
		)

	def save_search(self, query, total_found, area):

		cur = self.conn.cursor()
		cur.execute(
			"""
			INSERT INTO searches (query, total_found, area) VALUES (?, ?, ?)
			""",
			(query, total_found, area)
		)

		self.conn.commit()
		return cur.lastrowid

	def link_vacancies(self, search_id, vacs):

		cur = self.conn.cursor()
		rows_to_insert = [(search_id, vac.id) for vac in vacs]
		
		cur.executemany(
			"""
			INSERT INTO search_vacancy (search_id, vacancy_id) VALUES(?, ?)
			ON CONFLICT(search_id, vacancy_id) DO NOTHING
			""",
			rows_to_insert
		)

	def save_skills(self, vacancy_id, skills):

		cur = self.conn.cursor()

		for skill in skills:
			
			cur.execute(
				"""
				INSERT INTO skills (name) VALUES (?)
				ON CONFLICT(name) DO NOTHING
				""",
				(skill,)
			)

			cur.execute(
				"""
				INSERT INTO vacancy_skills (vacancy_id, skill_id)
				SELECT
					?,
					id
				FROM skills
				WHERE name = ?
				ON CONFLICT (vacancy_id, skill_id) DO NOTHING
				""",
				(vacancy_id, skill)
			)

	def save_salary(self, vacancy_id, salary):

		cur = self.conn.cursor()

		cur.execute(
			"""
			UPDATE vacancies 
				SET salary_from = ?, salary_to = ?, currency = ?
			WHERE id = ?
			""",
			(salary.from_, salary.to, salary.currency, vacancy_id)
		)

	def save_published_at(self, vacancy_id, published_at):
		
		cur = self.conn.cursor()
		cur.execute(
			"""
			UPDATE vacancies
				SET published_at = date(?)
			WHERE id = ?
			""",
			(published_at, vacancy_id)
		)

	def get_without_details(self, limit):

		cur = self.conn.cursor()

		rows = cur.execute(
			"""
			SELECT
			*
			FROM vacancies
			WHERE details_loaded = 0
			ORDER BY id
			LIMIT ?
			""",
			(limit,)
		).fetchall()

		return rows

	def mark_details_loaded(self, vacancy_id):

		cur = self.conn.cursor()
		
		cur.execute(
			"""
			UPDATE vacancies
			SET details_loaded = ?
			WHERE id = ?
			""",
			(1, vacancy_id)
		)





