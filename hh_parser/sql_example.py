from hh_parser.clients.sync_client import HHClient
from hh_parser.clients.fake_client import FakeClient
from hh_parser.models import Vacancy
from hh_parser.services.collector import Collector
from hh_parser.make_repo import VacancyRepository
from hh_parser.storage.db import init_db, get_connection
import time
import logging
from hh_parser.parsers import parse_search_page_html, parse_vacancy_page_html, parse_total_found
from pathlib import Path


FIXTURES = Path(__file__).resolve().parents[1] / 'tests' / 'fixtures'

search_page = Path(FIXTURES / 'search_page.html').read_text(encoding='utf-8')


count_vacs = parse_total_found(search_page)

vacs = parse_search_page_html(search_page)

conn = get_connection()

init_db(conn)

repo = VacancyRepository(conn)

repo.save_employers(vacs)

repo.save_vacancies(vacs[:10])
repo.save_vacancies(vacs[10:])

rows = repo.conn.execute(
	"""
	SELECT *
	FROM employers
	"""
).fetchall()

print(rows)


query = 'machine learning'


with FakeClient(search_page_path=FIXTURES / 'search_page.html', vacancies_ids={139876655: FIXTURES / 'vacancy_without_skills.html'}) as client:

	db_path = Path('data/hh.db')
	db_path.parent.mkdir(exist_ok=True)

	conn = get_connection(db_path)

	init_db(conn)

	repo = VacancyRepository(conn)
	
	collector = Collector(client, repo, parse_search_page_html=parse_search_page_html, parse_vacancy_page_html=parse_vacancy_page_html, parse_total_found=parse_total_found)
	collector.collect(query, pages=2, area=1)
	conn.commit()

	rows = repo.conn.execute(
		"""
		SELECT *
		FROM search_vacancy sv
		JOIN vacancies v ON v.id = sv.vacancy_id
		"""
	).fetchall()

	search_rows = repo.conn.execute(
		"""
		SELECT *
		FROM searches
		"""
	).fetchall()
	print(search_rows)

	
	vacancy_page = client.get_vacancy_page(139876655)

	result = parse_vacancy_page_html(vacancy_page)


	repo.save_skills(139876655, result['skills'])
	repo.save_published_at(139876655, result['published_at'])


	print(repo.conn.execute(
		"""
		SELECT *
		FROM vacancies
		WHERE id = 139876655
		"""
	).fetchone())

	# print(repo.get_without_details(limit=20))

	repo.mark_details_loaded(139876655)

	conn.commit()
	
	rows1 = repo.conn.execute(
		"""
		SELECT *
		FROM vacancy_skills
		"""
	).fetchall()

	# print(rows1)

	# print(repo.get_without_details(limit=20))


"""Проверка индексов"""
# conn = get_connection()
# init_db(conn)

# print(conn.execute(
# 	"""
# 	PRAGMA index_list(vacancies)
# 	"""
# ).fetchall())
# print(conn.execute(
# 	"""
# 	PRAGMA index_list(vacancy_skills)
# 	"""
# ).fetchall())



"""Проверка заполнения published_at"""
# vacancy_page = Path('/Users/vladimirmonastirsky/selfedu/парсер_ХХ/tests/fixtures/vacancy_with_skills.html').read_text(encoding='utf-8')

# vacancy_page = parse_vacancy_page_html(vacancy_page)
# print(vacancy_page)