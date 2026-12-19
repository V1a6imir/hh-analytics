from pathlib import Path
import pytest
from hh_parser.parsers import parse_search_page_html, text_or_none, parse_vacancy_page_html, parse_total_found
from bs4 import BeautifulSoup
from hh_parser.models import Salary
from hh_parser.clients.fake_client import FakeClient
from hh_parser.clients.exceptions import NotFoundError



FIXTURES = Path(__file__).parent / 'fixtures'

@pytest.mark.parametrize(
		'result',
		[
			20
		]
)

def test_len_of_search_page(result):

	html = (FIXTURES / 'search_page.html').read_text(encoding='utf-8')
	
	_len = len(parse_search_page_html(html))

	assert _len == result

@pytest.mark.parametrize(
		'index, vacancy_id, vacancy_name, rating, company_name, area, experience',
		[
			(
				0,
				'139876655',
				'Наладчик-программист \\ оператор станков с ЧПУ (токарная группа)',
				'3.3',
				'Хохлов Максим',
				'Санкт-Петербург',
				'between1And3'
			),
			(
				1,
				'139812490',
				'Программист-преподаватель',
				None,
				'Kiber One',
				'Коломна, улица Октябрьской Революции, 362',
				'noExperience'
			)
		]
)

def test_card_els(index, vacancy_id, vacancy_name, rating,  company_name, area, experience):
	html = (FIXTURES / 'search_page.html').read_text(encoding='utf-8')
		
	cards = parse_search_page_html(html)

	assert cards[index].id == int(vacancy_id)
	assert cards[index].title == vacancy_name
	
	expected_rating = float(rating) if rating else None
	assert cards[index].rating == expected_rating

	assert cards[index].employer == company_name
	assert cards[index].area == area
	assert cards[index].experience == experience

def test_experience():
	html = (FIXTURES / 'search_page.html').read_text(encoding='utf-8')
		
	cards = parse_search_page_html(html)
	assert all(card.experience is not None for card in cards)
	


def test_if_none():

	value = BeautifulSoup('<div></div>', 'html.parser')
	check = text_or_none(value, '[data-qa="serp-item__title-text"]')
	assert check is None

def test_if_have_text():

	value = BeautifulSoup('<div>        bababa c bebebe   </div>', 'html.parser')
	check = text_or_none(value, 'div')
	assert check == 'bababa c bebebe'



def test_vacancy_with_skills():

	html = (FIXTURES / 'vacancy_with_skills.html').read_text(encoding='utf-8')

	vacancy = parse_vacancy_page_html(html)

	assert vacancy['skills'] == ['.Net', 'Elasticsearch', 'vLLM', 'MCP', 'RAG']



def test_vacancy_without_skills():

	html = (FIXTURES / 'vacancy_without_skills.html').read_text(encoding='utf-8')

	vacancy = parse_vacancy_page_html(html)

	assert vacancy['skills'] == []



def test_salary():

	html = (FIXTURES / 'vacancy_with_skills.html').read_text(encoding='utf-8')

	vacancy = parse_vacancy_page_html(html)

	result = Salary.from_text(vacancy['salary'])

	assert result.to == 300000




def test_fake_client_search_page():

	fake = FakeClient(FIXTURES / 'search_page.html', {})

	cards = parse_search_page_html(fake.get_search_page('bro'))

	assert len(cards) == 20

def test_fake_client_vacancy_page():
	
	fake = FakeClient('', {'139322064': FIXTURES / 'vacancy_with_skills.html'})

	vacancy_page = parse_vacancy_page_html(fake.get_vacancy_page('139322064'))

	assert vacancy_page['skills'] == ['.Net', 'Elasticsearch', 'vLLM', 'MCP', 'RAG']


def test_fake_client_vacancy_page_unkonwn_id():
	
	fake = FakeClient('', {'139322064': FIXTURES / 'vacancy_with_skills.html'})

	with pytest.raises(NotFoundError):
		fake.get_vacancy_page('1393229999')

def test_fake_client_no_session():

	with FakeClient(FIXTURES / 'search_page.html', {}) as c:
		cards = parse_search_page_html(c.get_search_page('bro'))

	assert len(cards) == 20

def test_total_vacancies_count():

	with FakeClient(FIXTURES / 'search_page.html', {}) as c:
		count_vacs = parse_total_found(c.get_search_page('developer'))

	assert count_vacs == 105050
