class Solution(object):
    def replaceElements(self, arr):
        """
        :type arr: List[int]
        :rtype: List[int]
        """
        if (len(arr)==1): 
            arr[len(arr)-1] = -1
            return arr
        max_val = arr[len(arr)-1]
        arr[len(arr)-1] = -1
        for i in range(len(arr)-2,-1,-1):
            temp = arr[i]
            arr[i]=max_val
            if (temp > max_val):
                max_val = temp
        return arr
