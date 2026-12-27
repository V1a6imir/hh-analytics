import aiohttp
import asyncio
from hh_parser.clients.base import AsyncBaseClient
from hh_parser.config import URL, CARD_URL, REQUEST_DELAY, TIMEOUT, MAX_RETRIES, RETRY_DELAY
import hh_parser.clients.exceptions as ex
import logging

logger = logging.getLogger(__name__)

class AsyncHHClient(AsyncBaseClient):

	def __init__(self, semaphore):
		
		self.semaphore = semaphore

	
	
	async def __aenter__(self):

		timeout = aiohttp.ClientTimeout(total=TIMEOUT)

		self.session = aiohttp.ClientSession(timeout=timeout)

		return self

	

	async def close(self):

		await self.session.close()



	async def get_search_page(self, query,
	                          page_number=1, region=None, per_page=None, salary_mode=None, district=None,
							  metro=None, work_schedule_by_days=None):

		payload = {
			'text': query,
			'page': page_number - 1,
			'area': region,
			'items_on_page': per_page,
			'salary_mode': salary_mode,
			'district': district,
			'metro': metro,
			'work_schedule_by_days': work_schedule_by_days

		}

		clean_payload = {k: v for k, v in payload.items() if v is not None}

		text = self._make_attempts(URL, params=clean_payload)
		
		return await text

	

	async def get_vacancy_page(self, vacancy_id):

		url = CARD_URL + str(vacancy_id)

		text = await self._make_attempts(url)

		return text

	
		
	async def _get_html(self, url, params=None):

		
		async with self.semaphore:

			try:

				await asyncio.sleep(REQUEST_DELAY)
				async with self.session.get(url, params=params) as response:
					
					if response.status == 404:
						raise ex.NotFoundError(f'Не удалось найти страницу | {url} | {response.status}')
		
					if response.status == 403:
						raise ex.BlockedError(f'Доступ заблокирован | {url} | {response.status}')
		
					if response.status >= 500:
						raise ex.ServerError(f'Проблемы на сервере | {url} | {response.status}')
		
					if response.status == 429:
						raise ex.TooManyRequestsError(f'Слишком частые запросы - нужна пауза | {url} | {response.status}')
		
					if response.status != 200:
						raise ex.ClientError(f'Ошибка | {url} | {response.status}')
					
					
					text = await response.text()

					return text
		
			
			except (asyncio.TimeoutError, aiohttp.ClientConnectionError) as e:
				raise ex.NetworkError(f'Ошибка соединения | {url}') from e

			except aiohttp.ClientError as e:
				raise ex.ClientError(f'Ошибка соединения | {url}') from e


	async def _make_attempts(self, url, params=None):

		for attempt in range(1, MAX_RETRIES + 1):

			try:
				logger.info('Отправляю запрос на %s | параметры запроса %s', url, params)
				
				return await self._get_html(url, params)

			except ex.RetryableError as e:

				if attempt == MAX_RETRIES:
					logger.error('Не удадлось получить страницу %s', url)
					raise


				pause = (2 ** (attempt - 1)) * RETRY_DELAY
				logger.warning('Попытка %s из %s: %s | пауза = %s', attempt, MAX_RETRIES, e, pause)

				await asyncio.sleep(pause)




		

async def main():
	
	async with AsyncHHClient(asyncio.Semaphore(3)) as client:

		html = await client.get_search_page('python')

		print(client.session.timeout.total)


if __name__ == "__main__":
	asyncio.run(main())