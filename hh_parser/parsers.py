from hh_parser.models import Vacancy
from bs4 import BeautifulSoup
import re


def text_or_none(card, selector, attr=None):
	el = card.select_one(selector)
	if not el:
		return None
	if attr:
		return el.get(attr)
	return el.get_text(strip=True)

def parse_search_page_html(search_page):

	soup = BeautifulSoup(search_page, 'html.parser')
	cards = soup.select('[data-qa~="vacancy-serp__vacancy"]')
	vacancies = []

	for card in cards:

		experience = card.select_one('[data-qa^="vacancy-serp__vacancy-work-experience"]')

		vacancy = {
			'url': card.select_one('[data-qa="serp-item__title"]')['href'],
			'id': card.select_one('div[id]')['id'],
			'vacancy_name': text_or_none(card, '[data-qa="serp-item__title-text"]'),
			'rating': text_or_none(card, '[data-qa="company-review-rating-value"]'),
			'company_name': text_or_none(card, '[data-qa="vacancy-serp__vacancy-employer-text"]'),
			'employer_id': int(card.select_one('[data-qa="vacancy-serp__vacancy-employer"]')['href'].split('/')[2].split('?')[0]),
			'area': text_or_none(card, '[data-qa="vacancy-serp__vacancy-address"]'),
			'experience': experience['data-qa'].removeprefix('vacancy-serp__vacancy-work-experience-') if experience else None

		}

		vacancies.append(Vacancy.from_dict(vacancy))
		
	return vacancies

def parse_vacancy_page_html(vacancy_page):


	soup = BeautifulSoup(vacancy_page, 'html.parser')
	
	salary = text_or_none(soup, '[data-qa="vacancy-salary"]')
	
	# find_all вернет пустой список если ничего не найдет
	skills = soup.find_all('li', attrs={'data-qa': 'skills-element'})
	
	skill_names = [s.get_text(strip=True).replace('\xa0', ' ').replace('\u202f', ' ') for s in skills]

	published_at = text_or_none(soup, 'time[datetime]', attr='datetime')

	return {'salary': salary, 'skills': skill_names, 'published_at': published_at}


def parse_total_found(search_page):

	soup = BeautifulSoup(search_page, 'html.parser')

	count_vacancies = text_or_none(soup, '[data-qa="title-container"]').replace(' ', '').replace('\xa0', '').replace('\u202f', '')

	count_vacs = [int(x) for x in re.findall(r'\d+', count_vacancies)]

	return int(count_vacs[0])

	


