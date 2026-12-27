from hh_parser.make_repo import VacancyRepository
from hh_parser.storage.db import init_db, get_connection
from hh_parser.models import Salary
from hh_parser.clients.exceptions import ClientError
import asyncio
import logging

logger = logging.getLogger(__name__)


class Collector:
	def __init__(self, client, repo, parse_search_page_html, parse_vacancy_page_html, parse_total_found):
		
		self.client = client
		self.repo = repo
		self.parse_search_page_html = parse_search_page_html
		self.parse_vacancy_page_html = parse_vacancy_page_html
		self.parse_total_found = parse_total_found
	
	def collect(self, query, pages=1, area=None, per_page=None):

		if pages is None:
			
			search_page = self.client.get_search_page(query, region=area, per_page=per_page)
			
			total_found = self.parse_total_found(search_page)
			
			search_id = self.repo.save_search(query, total_found, area)

			vacs = self.parse_search_page_html(search_page)

			self.repo.save_employers(vacs)

			self.repo.save_vacancies(vacs)

			self.repo.link_vacancies(search_id, vacs)

		else:
			for i in range(1, pages + 1):
				search_page = self.client.get_search_page(query, page_number=i, region=area, per_page=per_page)

				if i == 1:
				
					total_found = self.parse_total_found(search_page)
					
					search_id = self.repo.save_search(query, total_found, area)
	
				vacs = self.parse_search_page_html(search_page)

				self.repo.save_employers(vacs)
	
				self.repo.save_vacancies(vacs)
	
				self.repo.link_vacancies(search_id, vacs)


		return search_id

	
	def collect_details(self, vacancy_ids: list):

		res = {}

		for vac_id in vacancy_ids:
			
			try:
			
				vacancy_page_html = self.client.get_vacancy_page(vac_id)

				parsed_vacancy = self.parse_vacancy_page_html(vacancy_page_html)

				res[vac_id] = parsed_vacancy
			
			except ClientError as e:

				logger.warning(f'Ошибка получена на вакансии: {vac_id} | Текст ошибки: {e}')
				continue


		return res

	async def collect_details_async(self, vacancy_ids: list):

		res = {}

		tasks = []
		
		for vac_id in vacancy_ids:

			tasks.append(self.client.get_vacancy_page(vac_id))

		html_pages = await asyncio.gather(*tasks, return_exceptions=True)

		for vac_id, page in zip(vacancy_ids, html_pages):

			if isinstance(page, ClientError):

				logger.warning(f'Ошибка получена на вакансии: {vac_id} | Текст ошибки: {page}')
				continue
			
			parsed_page = self.parse_vacancy_page_html(page)
			res[vac_id] = parsed_page

		return res


	def save_details(self, details):

		for vac_id, vac_details in details.items():

			self.repo.save_skills(vac_id, vac_details['skills'])

			salary = Salary.from_text(vac_details['salary'])

			if salary:
				self.repo.save_salary(vac_id, salary)

			self.repo.save_published_at(vac_id, vac_details['published_at'])
			self.repo.mark_details_loaded(vac_id)







		

