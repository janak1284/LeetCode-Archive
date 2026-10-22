class Solution(object):
    def longestCommonPrefix(self, strs):
        """
        :type strs: List[str]
        :rtype: str
        """
        st = strs[0]
        for i in range(1,len(strs)):
            while not strs[i].startswith(st):
                st = st[:-1]
                if not st:
                    return ""
        return st
        