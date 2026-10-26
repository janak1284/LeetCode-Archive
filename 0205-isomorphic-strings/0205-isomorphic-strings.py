class Solution(object):
    def isIsomorphic(self, s, t):
        """
        :type s: str
        :type t: str
        :rtype: bool
        """
        map = dict()
        seen = set()
        if (len(s)!=len(t)):
            return False
        for i in range(0,len(s)):
            if (s[i] not in map):
                if (t[i] in seen):
                    return False
                seen.add(t[i])
                map[s[i]] = t[i]
            else:
                if map[s[i]] != t[i]:
                    return False
        return True
        