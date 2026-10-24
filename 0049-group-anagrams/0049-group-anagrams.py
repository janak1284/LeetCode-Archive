class Solution(object):
    def groupAnagrams(self, strs):
        """
        :type strs: List[str]
        :rtype: List[List[str]]
        """
        anagram_map = defaultdict(list)
        for s in strs:
            sorteds = "".join(sorted(s))
            anagram_map[sorteds].append(s)
        return list(anagram_map.values())