package store

import "testing"

func TestItem(t *testing.T) {
	item := Item{SKU: "a", Count: 1}
	if item.Count != 1 {
		t.Fatal("count")
	}
}
