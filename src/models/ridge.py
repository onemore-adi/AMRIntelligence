"""Ridge regression with training-only feature scaling and an unpenalized intercept."""
from dataclasses import dataclass
from math import fsum
from statistics import fmean, pstdev


def solve(matrix, rhs):
    """Solve the small, nonsingular Ridge system with partial pivoting."""
    augmented = [list(row) + [value] for row, value in zip(matrix, rhs)]
    size = len(augmented)
    for column in range(size):
        pivot = max(range(column, size), key=lambda row: abs(augmented[row][column]))
        augmented[column], augmented[pivot] = augmented[pivot], augmented[column]
        row = augmented[column]
        divisor = row[column]
        augmented[column] = [value / divisor for value in row]
        for other in range(size):
            if other != column:
                factor = augmented[other][column]
                augmented[other] = [
                    value - factor * reference
                    for value, reference in zip(augmented[other], augmented[column])
                ]
    return tuple(row[-1] for row in augmented)


@dataclass(frozen=True)
class Ridge:
    centers: tuple[float, ...]
    scales: tuple[float, ...]
    intercept: float
    weights: tuple[float, ...]

    @classmethod
    def fit(cls, features, targets, penalty):
        columns = list(zip(*features))
        centers = tuple(fmean(column) for column in columns)
        scales = tuple(pstdev(column) or 1.0 for column in columns)
        standardized = [
            [(value - center) / scale for value in column]
            for column, center, scale in zip(columns, centers, scales)
        ]
        intercept = fmean(targets)
        centered = [value - intercept for value in targets]
        system = [
            [
                fsum(x * y for x, y in zip(left, right)) + (penalty if i == j else 0)
                for j, right in enumerate(standardized)
            ]
            for i, left in enumerate(standardized)
        ]
        rhs = [fsum(x * y for x, y in zip(column, centered)) for column in standardized]
        return cls(centers, scales, intercept, solve(system, rhs))

    def predict(self, features):
        return self.intercept + fsum(
            weight * (value - center) / scale
            for weight, value, center, scale in zip(self.weights, features, self.centers, self.scales)
        )
