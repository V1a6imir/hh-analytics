from hh_parser.clients.base import BaseClient
from pathlib import Path
from hh_parser.clients.exceptions import NotFoundError

class FakeClient(BaseClient):

	def __init__(self, search_page_path, vacancies_ids):

		self.search_page_path = search_page_path
		self.vacancies_ids = vacancies_ids

	def get_search_page(self, query,
				page_number=1, region=None, per_page=None,
				salary_mode=None, district=None,
				metro=None, work_schedule_by_days=None):

		return self._get_text(self.search_page_path)

	
	def get_vacancy_page(self, vacancy_id):
		
		if vacancy_id in self.vacancies_ids:
			return self._get_text(self.vacancies_ids[vacancy_id])
		else:
			raise NotFoundError(f'Ключ id = {vacancy_id} отсутствует в словаре')
	
	
	def _get_text(self, path):

		return Path(path).read_text(encoding='utf-8')



