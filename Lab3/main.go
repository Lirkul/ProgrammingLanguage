package main

import (
	"crypto/sha256"
	"encoding/hex"
	"fmt"
	"math/rand"
	"os"
	"strconv"
	"time"
)

type Token struct {
	Data          string
	RecipientHash string
	TTL           int
}

func CalculateHash(id int) string {
	hash := sha256.Sum256([]byte(strconv.Itoa(id)))
	return hex.EncodeToString(hash[:])
}

func Node(id int, in <-chan Token, out chan<- Token, size int) {
	myHash := CalculateHash(id)
	fmt.Printf("Node %d started. Hash: %s...\n", id, myHash[:8])

	for token := range in {
		time.Sleep(500 * time.Millisecond)

		fmt.Printf("[Node %d] Received token. TTL: %d. Target: %s...\n", 
			id, token.TTL, token.RecipientHash[:8])

		if token.RecipientHash == myHash {
			fmt.Printf("[Node %d] MESSAGE DELIVERED! Data: %s\n", id, token.Data)
			
			newRecipientID := rand.Intn(size)
			for newRecipientID == id {
				newRecipientID = rand.Intn(size)
			}
			
			newMsg := Token{
				Data:          fmt.Sprintf("Msg from %d to %d", id, newRecipientID),
				RecipientHash: CalculateHash(newRecipientID),
				TTL:           size + 2,
			}
			
			fmt.Printf("[Node %d] Generated NEW message for Node %d (Hash: %s...)\n", 
				id, newRecipientID, newMsg.RecipientHash[:8])
			
			go func(t Token) { out <- t }(newMsg)

		} else {
			if token.TTL <= 0 {
				fmt.Printf("[Node %d] Token TTL expired. Dropping message.\n", id)
				continue
			}

			token.TTL--
			fmt.Printf("[Node %d] Passing token to next node.\n", id)
			out <- token
		}
	}
}

func main() {
	if len(os.Args) < 2 {
		fmt.Println("Usage: go run main.go <number_of_nodes>")
		return
	}

	numNodes, err := strconv.Atoi(os.Args[1])
	if err != nil || numNodes < 2 {
		fmt.Println("Please provide a valid number of nodes (>= 2)")
		return
	}

	fmt.Printf("Initializing Token Ring with %d nodes...\n", numNodes)

	channels := make([]chan Token, numNodes)
	for i := 0; i < numNodes; i++ {
		channels[i] = make(chan Token, 10)
	}

	for i := 0; i < numNodes; i++ {
		go Node(i, channels[i], channels[(i+1)%numNodes], numNodes)
	}

	time.Sleep(1 * time.Second)

	targetNodeID := 1
	if targetNodeID >= numNodes {
		targetNodeID = 0
	}

	recipientID := rand.Intn(numNodes)
	for recipientID == targetNodeID {
		recipientID = rand.Intn(numNodes)
	}

	initialToken := Token{
		Data:          "Genesis Message",
		RecipientHash: CalculateHash(recipientID),
		TTL:           numNodes + 5,
	}

	fmt.Printf("[Main] Sending GENESIS message to Node %d. Final Recipient: Node %d\n", targetNodeID, recipientID)
	channels[targetNodeID] <- initialToken

	select {}
}
