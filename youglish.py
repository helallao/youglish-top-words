import time
import json
import random
from datetime import timedelta
from multiprocessing.dummy import Pool
from curl_cffi import requests
from bs4 import BeautifulSoup


class Pooler:
    def __init__(self, threads):
        self.threads = threads
        self.awaiting_processes = []
        self.pool = Pool(threads)
    
    def add(self, func, *args, **kwargs):
        self.awaiting_processes.append((func, args, kwargs))
    
    def run(self, concurrent=True, callback=True, eta=True, minimum_percentage_diff=0.1):
        prc_count = len(self.awaiting_processes)
        unfinished_prc = object()
        start_time = time.time()
        last_percentage = 0
        minimum_percentage_diff = minimum_percentage_diff / 100
        self.results = [unfinished_prc] * prc_count
        
        def order_decorator(func, order):
            def wrapper(*args, **kwargs):
                result = func(*args, **kwargs)
                self.results[order] = result
                return result
            return wrapper
        
        def process_callback(x):
            if concurrent and self.awaiting_processes:
                try:
                    prc = self.awaiting_processes.pop(0)
                    self.pool.apply_async(
                        order_decorator(prc[0], prc_count - (len(self.awaiting_processes) + 1)),
                        *prc[1:],
                        callback=process_callback,
                        error_callback=process_callback)
                except Exception:
                    pass
        
        while unfinished_prc in self.results:
            if self.awaiting_processes:
                for _ in range(self.threads if len(self.awaiting_processes) > self.threads else len(self.awaiting_processes)):
                    prc = self.awaiting_processes.pop(0)
                    self.pool.apply_async(
                        order_decorator(prc[0], prc_count - (len(self.awaiting_processes) + 1)),
                        *prc[1:],
                        callback=process_callback,
                        error_callback=process_callback)
            
            if concurrent:
                unfinished_prc_count = self.results.count(unfinished_prc)
                
                while unfinished_prc in self.results:
                    time.sleep(0.05)
                    
                    if callback and self.results.count(unfinished_prc) != unfinished_prc_count:
                        unfinished_prc_count = self.results.count(unfinished_prc)
                        finished_prc_count = prc_count - unfinished_prc_count
                        
                        if (finished_prc_count / prc_count) - last_percentage <= minimum_percentage_diff:
                            continue
                        
                        if eta:
                            time_elapsed = time.time() - start_time
                            time_total = (time_elapsed / finished_prc_count) * prc_count
                            time_left = str(timedelta(seconds=time_total - time_elapsed))[:-3]
                        
                        last_percentage = finished_prc_count / prc_count
                        
                        print(f'Phase {finished_prc_count // self.threads}: [' +
                        ('#' * int(20 * (finished_prc_count / prc_count))).ljust(20, ' ') +
                        '] ' +
                        f'{last_percentage:.2%}' +
                        f' ETA: {time_left}' if eta else '')
            else:
                while self.results.count(unfinished_prc) != len(self.awaiting_processes):
                    time.sleep(0.05)
                
                unfinished_prc_count = self.results.count(unfinished_prc)
                finished_prc_count = prc_count - unfinished_prc_count
                
                if callback and (finished_prc_count / prc_count) - last_percentage >= minimum_percentage_diff:
                    if eta:
                        time_elapsed = time.time() - start_time
                        time_total = (time_elapsed / finished_prc_count) * prc_count
                        time_left = str(timedelta(seconds=time_total - time_elapsed))[:-3]
                    
                    last_percentage = finished_prc_count / prc_count
                    
                    print(f'Phase {finished_prc_count // self.threads}: [' +
                    ('#' * int(20 * (finished_prc_count / prc_count))).ljust(20, ' ') +
                    '] ' +
                    f'{last_percentage:.2%}' +
                    f' ETA: {time_left}' if eta else '')
        
        return self.results


class Youglish:
    def __init__(self):
        self.session = requests.Session(
            headers={
                'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
                'accept-language': 'en-US,en;q=0.9',
                'cache-control': 'no-cache',
                'dnt': '1',
                'pragma': 'no-cache',
                'priority': 'u=0, i',
                'referer': 'https://youglish.com',
                'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"',
                'sec-ch-ua-mobile': '?0',
                'sec-ch-ua-platform': '"Windows"',
                'sec-fetch-dest': 'document',
                'sec-fetch-mode': 'navigate',
                'sec-fetch-site': 'same-origin',
                'sec-fetch-user': '?1',
                'upgrade-insecure-requests': '1',
                'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36',
            },
            cookies={
                'JSESSIONID': '659F677F9EAA73EE9F17F7C3344FEB94',
                'width': '1031',
                'bakashot': 'Mw',
                'history': '52374842/a/english',
            },
            impersonate='chrome'
        )

    def collect_all_words(self):
        words = []

        for i in range(65, 91):
            words.extend(self.collect_words_for(i))

        return words

    def collect_words_for(self, ascii_index):
        words = []

        resp = self.session.get('https://youglish.com/browse.jsp', params={
            'lang': '0',
            'ch': str(ascii_index),
            'zone': '0'
        })
        soup = BeautifulSoup(resp.text, 'lxml')

        new_words = [x.getText() for x in soup.select('a[href^="/pronounce/"]')]
        words.extend(new_words)
        last_word = new_words[-1]

        print(new_words)

        while True:
            resp = self.session.get('https://youglish.com/browse.jsp', params={
                'lang': '0',
                'ch': str(ascii_index),
                'zone': '0',
                'next': last_word
            })
            soup = BeautifulSoup(resp.text, 'lxml')

            new_words = [x.getText() for x in soup.select('a[href^="/pronounce/"]')]
            words.extend(new_words)
            last_word = new_words[-1]

            print(new_words)

            if len(new_words) != 20:
                return words

    def get_pronunciation_count(self, word, proxies, retry=3):
        while True:
            try:
                resp = self.session.get(f'https://youglish.com/pronounce/{word}/english/cptc=1', proxy=random.choice(proxies), timeout=20)
                soup = BeautifulSoup(resp.text, 'lxml')

                count = soup.select_one('span[id="ttl_total"]')

                if count:
                    return word, int(count.getText())
                else:
                    if soup.select_one('div[id="info"][class="info"]'):
                        return word, 0
            except Exception:
                pass

    def get_all_pronunciation_counts(self, words, proxies, threads=1000):
        data = {}
        pool = Pooler(threads)

        for word in words:
            pool.add(self.get_pronunciation_count, word, proxies)

        for word, count in pool.run():
            if count != 0:
                data.update({
                    word: count
                })
        
        return data
