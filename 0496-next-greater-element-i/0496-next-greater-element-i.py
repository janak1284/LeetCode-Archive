class Solution(object):
    def nextGreaterElement(self, nums1, nums2):
        """
        :type nums1: List[int]
        :type nums2: List[int]
        :rtype: List[int]
        """
        arr = list()
        for i in range(0 , len(nums1)):
            j = 0
            while nums1[i] != nums2[j]:
                j+=1
            while j < len(nums2) and nums1[i] >= nums2[j]:
                j+=1
            if (j == len(nums2)):
                 arr.append(-1)
            else: 
                arr.append(nums2[j])
        return arr
            
