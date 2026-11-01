class Solution(object):
    def pivotIndex(self, nums):
        """
        :type nums: List[int]
        :rtype: int
        """
        current = 0
        right = sum(nums) - nums[current]
        left = 0
        while left != right:
            if current == len(nums)-1:
                return -1
            current +=1
            left += nums[current-1]
            right -= nums[current]
        return current