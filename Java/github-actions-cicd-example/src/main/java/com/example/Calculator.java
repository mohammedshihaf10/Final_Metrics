package com.example;

public class Calculator {
    public int add(int left, int right) {
        return left + right;
    }

    public int divide(int dividend, int divisor) {
        if (divisor == 0) {
            throw new IllegalArgumentException("divisor must not be zero");
        }
        return dividend / divisor;
    }

    public String classify(int value) {
        if (value < 0) {
            return "negative";
        }
        if (value == 0) {
            return "zero";
        }
        if (value % 2 == 0) {
            return "even";
        }
        return "odd";
    }

    public boolean isPriorityCustomer(int purchases, boolean hasCoupon, boolean isVip) {
        return purchases > 5 && (hasCoupon || isVip);
    }
}
