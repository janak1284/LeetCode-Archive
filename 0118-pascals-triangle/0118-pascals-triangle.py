class Solution(object):
    def generate(self, numRows):
        """
        :type numRows: int
        :rtype: List[List[int]]
        """
        pascal_list = []
        for i in range(1,numRows+1):
            l = [1]*i
            if i>2:
                j = 0
                while (j!=i-2):
                    l[j+1] = pascal_list[-1][j]+pascal_list[-1][j+1]
                    j+=1
            pascal_list.append(l)
        return pascal_list
