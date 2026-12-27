from abc import ABC, abstractmethod

class BaseClient(ABC):

	def __enter__(self):
		
		return self

	def close(self):
		
		pass

	def __exit__(self, exc_type, exc, tb):
		
		self.close()


	@abstractmethod
	def get_search_page(
			self, query,
			page_number=1, region=None, per_page=None,
			salary_mode=None, district=None,
			metro=None, work_schedule_by_days=None
	):
		
		pass		


	@abstractmethod
	def get_vacancy_page(self, vacancy_id):

		pass


class AsyncBaseClient(ABC):

	async def __aenter__(self):
		
		return self

	async def close(self):
		
		pass

	async def __aexit__(self, exc_type, exc, tb):

		await self.close()

	@abstractmethod
	async def get_search_page(self, query,
				page_number=1, region=None, per_page=None,
				salary_mode=None, district=None,
				metro=None, work_schedule_by_days=None):
		
		pass

	@abstractmethod
	async def get_vacancy_page(self,vacancy_id):
		
		pass





