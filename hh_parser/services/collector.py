from hh_parser.make_repo import VacancyRepository
from hh_parser.storage.db import init_db, get_connection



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
		

