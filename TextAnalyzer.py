import requests, re
from bs4 import BeautifulSoup
from collections import Counter
import statistics as stats
import string
%matplotlib inline
import pandas as pd

#create your class here
class TextAnalyzer:
    "A text analyzer that analyzes either a valid URL, path to a text file or a string of text."
    def __init__(self, src, src_type='discover'):
        """A text analyzer
        
        Keyword arguments:
        src (str)
            -- A valid URL beginning with “http”
            -- A path to a text file ending with the file extension “txt”
            -- A string of text
        src_type
            -- 'discover' : discover (default) 
            -- 'url' : url
            -- 'path' : path
            -- 'text' : text
        """
        self._src_type = None
        self._content = src
        self._orig_content = src
        if src_type == 'discover':
            # If the src begins with “http”, it is a url.
            if src.startswith('http'):
                self._src_type = 'url'
                url = self._content
                r = requests.get(url)
                self._content = r.text
                self._orig_content = self._content
            # If the src ends in “txt”, it is a path.
            elif src.endswith('txt'):
                self._src_type = 'path'
                # Open file
                with open(path, encoding='utf-8') as f:
                    self._content = f.read().split()
            # Otherwise, it is text.
            else:
                self._src_type = 'text'
        elif src_type == 'url':
            self._src_type = 'url'
            url = self._content
            r = requests.get(url)
            self._content = r.text
            self._orig_content = self._content
        elif src_type == 'path':
            self._src_type = 'path'
            # Open file
            with open(path, encoding='utf-8') as f:
                self._content = f.read().split()
        elif src_type == 'text':
            self._src_type = 'text'
        else:
            raise Exception('src_type must be discover, url, path, or text')
    
    @property
    def avg_word_length(self):
        """The average word length in _content rounded to the 100th place (e.g, 3.82)."""
        list_of_words = self._content
        if self._src_type != 'path':
            list_of_words = self._content.split()
        words = [word.strip(string.punctuation) for word in list_of_words]
        len_words = len(words)
        sum_len = sum(len(word) for word in words)
        avg_len = round( (sum_len / len_words) , 2)
        return avg_len
    
    @property
    def word_count(self):
        """The number of words in _content."""
        list_of_words = self._content
        if self._src_type != 'path':
            list_of_words = list_of_words.split()
        return len(list_of_words)
    
    @property
    def distinct_word_count(self):
        """The number of distinct words in _content. This should not be case sensitive: ”You” and “you” should be considered the same word."""
        list_of_words = self._content
        if self._src_type != 'path':
            list_of_words = self._content.split()
        l_set = set([word.upper() for word in list_of_words])
        return len(l_set)
    
    @property
    def words(self):
        """A list of all words used in _content, including repeats, in all uppercase letters."""
        list_of_words = self._content
        if self._src_type != 'path':
            list_of_words = list_of_words.split()
        return [word.upper() for word in list_of_words]
    
    @property
    def positivity(self):
        """A positivity score calculated as follows:
          - Create local tally variable with initial value of 0.
          - Increment tally by 1 for every word in self.words found in positive.txt (in same directory)
          - Decrement tally by 1 for every word in self.words found in negative.txt (in same directory)"""
        tally = 0
        # Open positive.txt (in same directory)
        with open('./positive.txt', encoding='utf-8') as f:
            positive = f.read().splitlines()
        # Open negative.txt (in same directory)
        with open('./negative.txt', encoding='utf-8') as f:
            negative = f.read().splitlines()

        #  self._content
        #  Convert & capitalize self.words to a list
        list_of_words = self.words
        
        for word in list_of_words:
            # Increment tally by 1 for every word in self.words found in positive.txt (in same directory)
            if word in positive:
                tally += 1
            # Decrement tally by 1 for every word in self.words found in negative.txt (in same directory)
            if word in negative:
                tally -= 1 
        # Calculate score
        return round( tally / self.word_count * 1000 )       
        
    def set_content_to_tag(self, tag, tag_id=None):
        """Changes _content to the text within a specific element of an HTML document.

        Keyword arguments:
        tag (str) : Tag to read
        tag_id (str) : ID of tag to read
            -- None (default)
        """
        # url = self._content
        # r = requests.get(url)
        # content = r.text
        soup = BeautifulSoup(self._content, 'lxml')
        try:
            if tag_id == None:
                found_tag = soup.find(tag)
            else:
                found_tag_ID = soup.find(tag, id=tag_id)
            self._content = found_tag_ID.text
        except:
            print(f'HTML does not contain {tag}.')
            raise
        
    
    def reset_content(self):
        """Resets _content to full text that was originally loaded. """
        self._content = self._orig_content
    
    def _words(self, casesensitive=False):
        """Returns words in _content as list.
        
        Keyword arguments:
        casesensitive (boolean) : If False makes all words uppercase.
        """
        list_of_words = self._content
        if not casesensitive:
            list_of_words = self.words
        list_of_words = [word.strip(string.punctuation) for word in list_of_words]
        return list_of_words
    
    def common_words(self, minlen=1, maxlen=100, count=10, casesensitive=False):
        """Returns a list of 2-element tuples of the structure (word, num), where num is the number of times word shows up in _content.
        
        Keyword arguments:
        minlen (int) : Minimum length of words to include.
        maxlen (int) : Maximum length of words to include.
        count (int) : Number of words to include.
        casesensitive (boolean) : If False (default) makes all words uppercase.
        """
        list_of_words = self._content
        if self._src_type != 'path':
            list_of_words = list_of_words.split()
        if not casesensitive:
            list_of_words = TextAnalyzer._words(self,casesensitive)
        words = [w for w in list_of_words if minlen <= len(w) <= maxlen]
        c = Counter(words)
        common = c.most_common(count)
        return common
    
    def char_distribution(self, casesensitive=False, letters_only=False):
        """Returns a list of 2-element tuples of the format (char, num), where num is the number of times char shows up in _content.
        
        Keyword arguments:
        casesensitive (boolean) : If False (default) makes all words uppercase.
        letters_only (boolean) : If False (default) include non-letters.
        """
        list_of_words = self._content
        if not casesensitive:
            list_of_words = self.words
        if letters_only:
            list_of_words = self._words()
        chars = [c for word in list_of_words for c in word]
        c = Counter(chars)
        return c.most_common()     
        
    
    def plot_common_words(self, minlen=1, maxlen=100, count=10, casesensitive=False):
        """Plots most common words.
        
        Keyword arguments:
        minlen (int) : Minimum length of words to include.
        maxlen (int) : Maximum length of words to include.
        count (int) : Number of words to include.
        casesensitive (boolean) : If False (default) makes all words uppercase.
        """
        # Get the Data
        data = self.common_words(minlen,maxlen,count,casesensitive)
        
        words = [item[0] for item in data]
        counts = [item[1] for item in data]
        
        # Create the plot.
        plt_cw = pd.Series(counts, index=words).plot(
            kind = 'bar',
            title = 'Common Words'
        )
        # Include gridlines.
        plt_cw.grid(True)
    
    def plot_char_distribution(self, casesensitive=False, letters_only=False):
        """Plots character distribution.
                
        Keyword arguments:
        casesensitive (boolean) : If False (default) makes all words uppercase.
        letters_only (boolean) : If False (default) include non-letters.
        """
        data = self.char_distribution(casesensitive,letters_only)
        
        char = [item[0] for item in data]
        counts = [item[1] for item in data]
        
        # Create the plot.
        plt_cd = pd.Series(counts, index=char).plot(
            kind = 'bar',
            title = 'Character Distribution'
        )
        # Include gridlines.
        plt_cd.grid(True)
