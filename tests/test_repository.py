from hh_parser.storage.db import init_db, get_connection
from hh_parser.parsers import parse_search_page_html, parse_vacancy_page_html
from hh_parser.clients.fake_client import FakeClient
from hh_parser.make_repo import VacancyRepository
from hh_parser.models import Vacancy, Salary
from pathlib import Path

FIXTURES = Path(__file__).resolve().parent / 'fixtures'



def start_connection():

	with FakeClient(FIXTURES / 'search_page.html', None) as client:

		search_page = client.get_search_page('python')

		vacs = parse_search_page_html(search_page)

		conn = get_connection()

		init_db(conn)

		repo = VacancyRepository(conn)

		return repo, vacs



def test_vacancy_without_skills_is_marked_as_loaded():

	repo, vacs = start_connection()

	repo.save_employers(vacs[:2])

	repo.save_vacancies(vacs[:2])
	repo.save_skills(vacs[0].id, [])
	repo.mark_details_loaded(vacs[0].id)

	rows_without_details = repo.get_without_details(limit=10)

	assert [row[0] for row in rows_without_details] == [vacs[1].id]
	assert repo.conn.execute(
		"""
		SELECT COUNT(*) FROM vacancy_skills
		"""
	).fetchone()[0] == 0

def test_upsert_in_table():
	
	# Открываем соединение sqlite3
	conn = get_connection()
	init_db(conn)

	vac = [Vacancy(id=1, title='Грузчик')]

	repo = VacancyRepository(conn)

	repo.save_vacancies(vac)

	assert repo.conn.execute(
		"""
		SELECT title
		FROM vacancies
		WHERE id = 1
		"""
	).fetchone()[0] == 'Грузчик'

	new_vac = [Vacancy(id=1, title='Летчик')]
	
	repo.save_vacancies(new_vac)

	assert repo.conn.execute(
		"""
		SELECT id, title
		FROM vacancies
		WHERE id = 1
		"""
	).fetchall() == [(1, 'Летчик')]

def test_adding_fields_for_analysis():

	repo, vacs = start_connection()
	
	repo.save_employers(vacs)

	repo.save_vacancies(vacs)

	assert repo.conn.execute(
		"""
		SELECT 
			e.name,
			v.area,
			v.experience,
			v.rating
		FROM vacancies v
		JOIN employers e ON e.id = v.employer_id
		WHERE v.id = 137735261
		"""
	).fetchone() == ('Мидивисана', 'Минск', 'between3And6', None)

	assert repo.conn.execute(
		"""
		SELECT 
			rating
		FROM vacancies
		WHERE id = 139876655
		"""
	).fetchone()[0] == 3.3

def test_salary_saving():
	with FakeClient(FIXTURES / 'search_page.html', vacancies_ids={139060172: 'tests/fixtures/vacancy_with_skills.html'}) as client:

		search_page = client.get_search_page('python')
		vacs = parse_search_page_html(search_page)

		vacancy_page = client.get_vacancy_page(139060172)
		vacancy_info = parse_vacancy_page_html(vacancy_page)
		salary = Salary.from_text(vacancy_info['salary'])
		

		conn = get_connection()

		init_db(conn)
		
		repo = VacancyRepository(conn)

		repo.save_employers(vacs)

		repo.save_vacancies(vacs)

		repo.save_salary(139060172, salary)

		assert repo.conn.execute(
			"""
			SELECT 
				salary_from,
				salary_to,
				currency
			FROM vacancies
			WHERE id = 139060172
			"""
		).fetchone() == (None, 300000, '₽')


def test_vacancy_show_collected_time():

	repo, vacs = start_connection()

	repo.save_employers(vacs)
	repo.save_vacancies(vacs)

	old_vac = repo.conn.execute(
		"""
		SELECT title, collected_at
		FROM vacancies
		WHERE id = 137735261
		"""
	).fetchone()

	assert old_vac[0] == 'Инженер-конструктор (дизайн и разработка мебели)'

	new_vac = [Vacancy(id=137735261, title='Инженер')]

	repo.save_vacancies(new_vac)

	new_vac = repo.conn.execute(
		"""
		SELECT title, collected_at
		FROM vacancies
		WHERE id = 137735261
		"""
	).fetchone()

	assert new_vac[0] == 'Инженер'

	# Дата сбора вакансии не изменилась после изменения названия вакансии
	assert old_vac[1] == new_vac[1]
		








