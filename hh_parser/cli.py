import argparse
from pathlib import Path
from hh_parser.storage.db import get_connection, init_db
from hh_parser.make_repo import VacancyRepository
from hh_parser.clients.sync_client import HHClient
from hh_parser.clients.async_client import AsyncHHClient
from hh_parser.services.collector import Collector
from hh_parser.parsers import parse_search_page_html, parse_vacancy_page_html, parse_total_found
from contextlib import closing
import logging
from hh_parser.clients.exceptions import ClientError
import sys
import asyncio
import time

def positive_num(num):

	try:
		value = int(num)
	except ValueError:
		raise argparse.ArgumentTypeError(f'{num} - не является целым числом')
	if value <= 0:
		raise argparse.ArgumentTypeError('Вы не можете выбрать число 0 или меньше 0')
	else:
		return value



def main(argv=None):

	parser = argparse.ArgumentParser(description='Программа для сбора вакансий с hh.ru')

	parser.add_argument('--db', type=Path, default='data/hh.db', help='Задает путь к базе данных (по умолчанию %(default)s)')
	parser.add_argument('-v', '--verbose', action='store_true', help='Включает режим дебага')

	subcommand = parser.add_subparsers(dest='command', required=True)

	# Комнада для запуска коллектора

	collect_parser = subcommand.add_parser('collect', help='Собирает вакансии по поисковому запросу и сохраняет их в базу данных')

	collect_parser.add_argument('query', help='Поисковый запрос')
	collect_parser.add_argument('--pages',
	 type=positive_num, default=1, help='Количество страниц для парсинга (по умолчанию %(default)s)')
	collect_parser.add_argument('--area', type=int, help='Выбор региона')
	collect_parser.add_argument('--per-page', type=positive_num, help='Задает количество вакансий на одной странице')
	
	collect_parser.set_defaults(func=cmd_collect)

	# Команда для просмотра вакансий без деталей (навыки, зарплата)
	
	parser_details = subcommand.add_parser('details', help='Возвращает вакансии без навыков и зарплаты в базе')

	parser_details.add_argument('-l', '--limit', type=positive_num, default=5, help='Ограничиваем вывод вакансий до limit (по умолчанию %(default)s)')
	parser_details.add_argument('--async', action='store_true', dest='use_async', help='Флаг для включения асинхронного режима')

	parser_details.set_defaults(func=cmd_details)

	# Команад вывода статистики (реализую на этапе 7)

	parser_stats = subcommand.add_parser('stats', help='Вывод статистики')		
	parser_stats.add_argument('query', help='Поисковый запрос')

	parser_stats.set_defaults(func=cmd_stats)

	# Команда вывода графиков (сделаю на этапе 8)

	parser_plot = subcommand.add_parser('plot', help='Выводит графики')
	parser_plot.add_argument('type_plot', choices=['salaries', 'skills', 'experience'], help='Выбор типа графика')
	parser_plot.add_argument('--query', required=True, help='Поисковый запрос')
	parser_plot.add_argument('--save', type=Path, help='Сохранить изображение графика')

	parser_plot.set_defaults(func=cmd_plot)

	args = parser.parse_args(argv)

	if args.verbose:
		logging.basicConfig(level=logging.DEBUG)
	else:
		logging.basicConfig(level=logging.INFO)

	try:
		args.func(args)
	except ClientError as e:
		logging.error(e)
		sys.exit(1)



def cmd_collect(args):

	db_path = args.db
	db_path.parent.mkdir(exist_ok=True, parents=True)
	logging.debug(f'Путь к базе данных: {db_path}')

	with HHClient() as client:

		with closing(get_connection(db_path)) as conn:

			init_db(conn)
		
			repo = VacancyRepository(conn)

			collector = Collector(
				client, repo,
				parse_search_page_html, 
				parse_vacancy_page_html, 
				parse_total_found
			)

			search_id = collector.collect(args.query, args.pages, args.area, args.per_page)

			conn.commit()

			print(f'успешно собрано, search_id = {search_id}')


def cmd_details(args):

	db_path = args.db
	db_path.parent.mkdir(exist_ok=True, parents=True)
	logging.debug(f'Путь к базе данных: {db_path}')

	with closing(get_connection(db_path)) as conn:
	
		init_db(conn)
	
		repo = VacancyRepository(conn)

		vacs = repo.get_without_details(args.limit)
		vacs_ids = [vac[0] for vac in vacs]

		start = time.perf_counter()
		
		if args.use_async:

			print("Включен асинхронный режим")

			asyncio.run(run_details_async(vacs_ids, repo))

		else:

			print("Включен синхронный режим")

			with HHClient() as client:

				collector = Collector(
					client, repo,
					parse_search_page_html, 
					parse_vacancy_page_html, 
					parse_total_found
				)

				details = collector.collect_details(vacancy_ids=vacs_ids)

				collector.save_details(details=details)
			
		conn.commit()
		
		end = time.perf_counter()
				
		print(f'{(end - start):.2f} сек')
		




		# for vac in vacs:
		# 	print(vac[0], vac[1])


async def run_details_async(vacancy_ids, repo):

	semaphore = asyncio.Semaphore(3)

	async with AsyncHHClient(semaphore) as client:

		collector = Collector(
			client, repo, 
		    parse_search_page_html, 
			parse_vacancy_page_html, 
			parse_total_found
		)

		details = await collector.collect_details_async(vacancy_ids)

		collector.save_details(details)

		



def cmd_stats(args):
	print(args.query)

def cmd_plot(args):
	print(args.type_plot)


