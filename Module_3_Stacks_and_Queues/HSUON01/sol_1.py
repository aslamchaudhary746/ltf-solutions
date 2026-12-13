def findNextGreaterElement(subsetNumbers, fullNumbers):
    result = []

    for number in subsetNumbers:
        position = fullNumbers.index(number)
        answer = -1

        for i in range(position + 1, len(fullNumbers)):
            if fullNumbers[i] > number:
                answer = fullNumbers[i]
                break

        result.append(answer)

    return result
