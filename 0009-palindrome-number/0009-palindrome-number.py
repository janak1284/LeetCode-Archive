class Solution(object):
    def isPalindrome(self, x):
        """
        :type x: int
        :rtype: bool
        """
        temp = x
        reverse = 0 
        while temp>0:
            reverse = reverse*10 + temp%10
            temp= temp//10
        return (x == reverse)