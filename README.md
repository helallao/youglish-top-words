# youglish-top-words
First, collect the words from [youglish browse](https://youglish.com/browse.jsp?lang=0&ch=65&zone=0):

```python
import youglish

yg = youglish.Youglish()

with open('youglish_words.json', 'w') as fp, open('youglish_counts.json', 'w') as fp2:
    all_words = yg.collect_all_words()

    json.dump(all_words, fp)
    json.dump({x: None for x in all_words}, fp2)
```

Now you have a list of words and ``youglish_counts.json`` with no data inserted. To fill the data, we need to run the secondary function with proxies:

```python
proxies = [] # your proxies here

with open('youglish_counts.json') as fp:
    youglish_counts = json.load(fp)

with open('youglish_counts.json', 'w') as fp:
    remaining_words = [k for k, v in youglish_counts.items() if v == None]

    results = yg.get_all_pronunciation_counts(remaining_words, proxies)
    youglish_counts.update(results)

    json.dump(youglish_counts, fp)
```

Now we have the full data, we can rank the words by their number of uses:

```python
with open('youglish_counts.json') as fp:
    youglish_counts = json.load(fp)

for k, v in sorted(youglish_counts.items(), key=lambda x: x[1], reverse=True):
    print(k, v)

# the 39994933
# and 31640286
# to 28356207
# of 24115592
# a 22361211
# that 20750461
# ...
# himself 102845
# specifically 102780
# road 102758
# voice 102527
# significant 102465
# multiple 102451
# ...
# grocery 16965
# realm 16957
# minnesota 16954
# timeline 16954
# microphone 16950
# realizing 16947
```

There are 61642 words total. You can find the files on the repository.
