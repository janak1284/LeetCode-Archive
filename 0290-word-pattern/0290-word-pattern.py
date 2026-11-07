class Solution(object):
    def wordPattern(self, pattern, s):
        """
        :type pattern: str
        :type s: str
        :rtype: bool
        """
        seen_word = set()
        words = s.split()
        map1 = dict()
        if len(words) != len(pattern):
            return False
        for i in range(len(words)):
            char = pattern[i]
            word = words[i]
            if char not in map1:
                if word in seen_word:
                    return False
                map1[char] = word
                seen_word.add(word)
            elif map1[char] != word:
                return False
        return True