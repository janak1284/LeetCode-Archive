class Solution(object):
    def removeElement(self, nums, val):
        """
        :type nums: List[int]
        :type val: int
        :rtype: int
        """
        num = len(nums)
        i = 0
        while (i < num):
            if nums[i]==val:
                num -= 1
                nums[i]=nums[num]
            else:
                i+=1
        return num